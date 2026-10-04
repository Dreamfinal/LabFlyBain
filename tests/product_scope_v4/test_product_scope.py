from copy import deepcopy
from dataclasses import replace
import hashlib
from pathlib import Path
import unittest
from unittest.mock import patch
from labflybain import product_scope_v4 as scope

def extract(title="Acme releases browser Orion", record_id="raw1", time="2024-12-01T12:00:00Z"):
    return scope.extract_product_direct(title, record_id=record_id, observed_at_utc=time)

def complete(action="releases", **values):
    fields = {"actor": "Acme", "product": "browser Orion", "version": "2", "platform": "Windows",
              "geo": "Europe", "date": "2024-01-26", "episode": "1", **values}
    ga = " for general availability" if action in {"releases", "launches", "rolls out"} else ""
    return (f"{fields['actor']} {action} {fields['product']} version {fields['version']} for platform {fields['platform']}"
            f" in region {fields['geo']}{ga} on {fields['date']} release episode {fields['episode']}")

def supported_policy():
    return {"policy_version": "product-scope-policy-v1", "semantic_consumer_enabled": False,
            "allowed_scopes": [{"scope_id": scope.SCOPE_ID, "class": "PRODUCT_CHANGE",
                                "extractor_version": scope.EXTRACTOR_VERSION, "status": "SUPPORTED"}],
            "source_sha256": {name: hashlib.sha256((scope.ROOT/name).read_bytes()).hexdigest()
                              for name in [scope.FOUNDATION_PATH, scope.SELF_PATH]}}

class ProductScopeTests(unittest.TestCase):
    def test_phase_requires_literal_evidence_and_never_release_inference(self):
        for action, phase in [("launches", None), ("releases", None), ("rolls out", None),
                              ("unveils", "ANNOUNCEMENT"), ("adds support for", "SUPPORT_CHANGE")]:
            with self.subTest(action=action):
                row, = extract(f"Acme {action} browser Orion")
                self.assertEqual(row.phase, phase)
                self.assertEqual(row.fact.temporal_phase, phase)
                self.assertEqual(row.identity_status, "UNKNOWN_EPISODE")
        self.assertEqual(extract("Acme releases browser Orion for general availability")[0].phase, "GENERAL_AVAILABILITY")
        self.assertFalse(extract("Acme unveils browser Orion for general availability"))

    def test_finally_not_actor_or_phase_and_all_bindings_literal(self):
        title = "Acme Finally Rolls Out Much-Needed New Orion Feature."
        row, = extract(title)
        self.assertEqual(row.fact.subject, "Acme")
        self.assertEqual(row.fact.object_text, "Much-Needed New Orion Feature")
        self.assertIsNone(row.phase)
        for span in row.fact.bindings.values():
            self.assertEqual(title[span.start:span.end], span.text)
        self.assertEqual(row.fact.evidence_span, title[row.fact.span_start:row.fact.span_end])
        self.assertFalse(row.fact.evidence_span.endswith("."))

    def test_versions_dates_episodes_are_identifiers_not_quantities_or_sentiment(self):
        row, = extract(complete())
        self.assertEqual(row.fact.quantities, ())
        self.assertEqual(row.fact.quantity_evidence, ())
        self.assertEqual(row.fact.direction, 0)
        self.assertIsNone(row.fact.metric)
        self.assertIsNone(row.fact.instrument)
        self.assertIsNone(row.fact.market_session)

    def test_typed_link_retains_two_complete_source_versions(self):
        left, = extract(complete(), "raw1")
        right, = extract(complete("launches"), "raw2")
        link = scope.product_event_link(left, right)
        self.assertIsNotNone(link)
        self.assertEqual(link.source_fact_ids, (left.fact.fact_id, right.fact.fact_id))
        self.assertEqual(link.source_record_ids, ("raw1", "raw2"))
        self.assertEqual(link.literal_evidence, (left.fact.bindings, right.fact.bindings))
        self.assertNotEqual(left.fact.predicate, right.fact.predicate)
        self.assertEqual(left.fact.event_identity, right.fact.event_identity)

    def test_each_explicit_discriminator_separates_even_same_actor_product(self):
        left, = extract(complete())
        controls = [complete(version="3"), complete(geo="Asia"), complete(platform="Linux"),
                    complete(actor="Contoso"), complete(product="browser Lyra"),
                    complete(date="2024-01-27"), complete(episode="2"), complete("unveils"),
                    complete("adds support for")]
        for title in controls:
            with self.subTest(title=title):
                right, = extract(title, "raw2")
                self.assertNotEqual(left.fact.event_identity, right.fact.event_identity)
                self.assertIsNone(scope.product_event_link(left, right))

    def test_unknown_phase_or_episode_and_relative_today_never_merge(self):
        for title in ["Acme releases browser Orion", "Acme releases browser Orion today",
                      "Acme releases browser Orion version 2"]:
            left, = extract(title, "raw1")
            right, = extract(title, "raw2")
            self.assertIsNone(left.fact.period)
            self.assertIsNone(scope.product_event_link(left, right))
            self.assertNotEqual(left.fact.event_identity, right.fact.event_identity)

    def test_corrupted_identity_or_span_cannot_create_link(self):
        left, = extract(complete())
        right, = extract(complete("launches"), "raw2")
        forged = replace(right, identity_attributes={**right.identity_attributes, "version": "999"})
        self.assertIsNone(scope.product_event_link(left, forged))
        forged = replace(right, fact=replace(right.fact, subject="Contoso"))
        self.assertIsNone(scope.product_event_link(left, forged))
        bindings = dict(right.fact.bindings)
        bindings["version"] = replace(bindings["version"], start=0)
        self.assertIsNone(scope.product_event_link(left, replace(right, fact=replace(right.fact, bindings=bindings))))
        self.assertIsNone(scope.product_event_link(left, left))

    def test_negative_safety_never_donates_later_clause_or_modality(self):
        for title in ["Acme will launch browser Orion", "Rumor: Acme launching browser Orion",
                      "How to: Acme releases browser Orion", "Acme releases browser Orion; Contoso releases app Lyra",
                      "Acme releases browser Orion, not an actual release", "Acme And Contoso releases browser Orion",
                      "Acme launches rocket Orion", "Acme opens preorders for browser Orion",
                      "Acme expands browser Orion to Europe", "Acme discontinues browser Orion"]:
            with self.subTest(title=title):
                self.assertFalse(extract(title))

    def test_observation_is_valid_timezone_aware_and_not_event_date_proxy(self):
        self.assertFalse(extract(time="invalid"))
        self.assertFalse(extract(time="2024-12-01T12:00:00"))
        self.assertFalse(extract("Acme releases browser Orion on 2030-01-01"))
        self.assertFalse(extract("Acme releases browser Orion on 2024-02-30"))
        row, = extract("Acme releases browser Orion today")
        self.assertIsNone(row.fact.period)
        self.assertEqual(row.fact.bindings["relative_time"].text, "today")

    def test_qualifier_types_need_literal_markers_not_entity_name_knowledge(self):
        self.assertFalse(extract("Acme releases browser Orion for Windows"))
        self.assertFalse(extract("Acme releases browser Orion in Europe"))
        row, = extract("Acme releases browser Orion for platform Windows in region Europe")
        self.assertEqual(row.fact.bindings["platform_marker"].text, "platform")
        self.assertEqual(row.fact.bindings["geography_marker"].text, "region")
        self.assertEqual(row.identity_attributes["platform"], "windows")
        self.assertEqual(row.identity_attributes["geography"], "europe")
        self.assertEqual(row.identity_status, "UNKNOWN_EPISODE")

    def test_qualified_policy_accepts_only_exact_supported_scope_and_pinned_bytes(self):
        policy = supported_policy()
        self.assertTrue(scope._policy_supported(policy))
        with patch.object(scope, "_load_policy", return_value=policy):
            self.assertEqual(scope.extract_qualified_product("Acme releases browser Orion", record_id="raw1",
                              observed_at_utc="2024-12-01T12:00:00Z"), extract())

    def test_qualified_policy_drift_unknown_partial_extra_missing_all_fail_closed(self):
        base = supported_policy()
        mutations = []
        for status in ["PARTIAL", "UNSUPPORTED"]:
            p = deepcopy(base); p["allowed_scopes"][0]["status"] = status; mutations.append(p)
        p = deepcopy(base); p["allowed_scopes"][0]["scope_id"] = "UNKNOWN"; mutations.append(p)
        p = deepcopy(base); p["allowed_scopes"].append(dict(p["allowed_scopes"][0])); mutations.append(p)
        p = deepcopy(base); p["source_sha256"][scope.SELF_PATH] = "0"*64; mutations.append(p)
        p = deepcopy(base); p["source_sha256"].pop(scope.FOUNDATION_PATH); mutations.append(p)
        p = deepcopy(base); p["source_sha256"][scope.FOUNDATION_PATH] = "0"*64; mutations.append(p)
        p = deepcopy(base); p["semantic_consumer_enabled"] = True; mutations.append(p)
        for policy in [None, [], {}, *mutations]:
            with self.subTest(policy=policy):
                self.assertFalse(scope._policy_supported(policy))
                with patch.object(scope, "_load_policy", return_value=policy), patch.object(scope, "extract_product_direct") as fallback:
                    self.assertFalse(scope.extract_qualified_product("Acme releases browser Orion", record_id="raw1",
                                     observed_at_utc="2024-12-01T12:00:00Z"))
                    fallback.assert_not_called()

    def test_invalid_or_missing_policy_fails_closed(self):
        for error in [OSError("missing"), ValueError("bad JSON")]:
            with patch.object(Path, "read_text", side_effect=error):
                self.assertEqual(scope._load_policy(), {})
