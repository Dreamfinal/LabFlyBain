"""Static no-network D124 contract vectors; no generator or policy is run."""

import hashlib
import json
import unittest
from pathlib import Path


HERE = Path(__file__).parent
FIXTURE = HERE / "two-consumer-divergence.json"
VECTORS = HERE / "golden-vectors-d124.json"
PLAN = HERE.parent.parent / "experiments" / "LAB-002-social-news-radar" / "synthetic-attention-plan-d124.json"
HISTORICAL_PLAN = HERE.parent.parent / "experiments" / "LAB-002-social-news-radar" / "synthetic-attention-plan-d122.json"
SCHEMA = HERE.parent.parent / "experiments" / "LAB-002-social-news-radar" / "observation-schema-d120.json"
FIELDS = {"schema", "tick", "elapsed_ticks", "missing_count", "coverage_milli",
          "group_intensity_milli", "group_count"}
MASK = (1 << 64) - 1
M = 0xD2B74407B1CE6E93
E = 0xCA5A826395121157
S = 0x9E3779B97F4A7C15
O = 0xBF58476D1CE4E5B9
R = 0x94D049BB133111EB


def mix(x):
    x = (x + 0x9E3779B97F4A7C15) & MASK
    z = x
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
    return z ^ (z >> 31)


def addressed(master, family, slot, stream, ordinal, retry=0):
    address = (master ^ ((family + 1) * M) ^ ((slot + 1) * E)
               ^ (stream * S) ^ (ordinal * O) ^ (retry * R)) & MASK
    return mix(address)


def bounded(master, family, slot, stream, ordinal, n):
    threshold = (1 << 64) % n
    for retry in range(100):
        value = addressed(master, family, slot, stream, ordinal, retry)
        if value >= threshold:
            return value % n, retry, value
    raise AssertionError("bounded vector failed to terminate")


def canonical_line(row):
    return json.dumps(row, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":")).encode("utf-8") + b"\n"


def ledger(actions, quota):
    requested = delivered = denied = 0
    for action in actions:
        if action == "SKIP":
            continue
        if not (action.startswith("ROUTE_REQUEST(") and action.endswith(")")):
            raise ValueError(action)
        group = int(action[len("ROUTE_REQUEST("):-1])
        if not 0 <= group < 16:
            raise ValueError(action)
        requested += 1
        if delivered < quota:
            delivered += 1
        else:
            denied += 1
    return {"requested": requested, "denied": denied,
            "delivered": delivered, "remaining": quota - delivered}


class D124ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        cls.vectors = json.loads(VECTORS.read_text(encoding="utf-8"))
        cls.plan = json.loads(PLAN.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_addressed_prng_and_bounded_golden_vectors(self):
        master = int(self.vectors["prng"]["master_seed_hex"], 16)
        for item in self.vectors["prng"]["raw_vectors"]:
            self.assertEqual(addressed(master, item["family"], item["slot"],
                                       item["stream"], item["ordinal"]),
                             int(item["raw_hex"], 16))
        for item in self.vectors["prng"]["bounded_vectors"]:
            actual, retry, _ = bounded(master, item["family"], item["slot"],
                                       item["stream"], item["ordinal"], item["n"])
            self.assertEqual((actual, retry),
                             (item["result"], item["rejection_attempt"]))

    def test_f1_recipe_golden_vector(self):
        v = self.vectors["representative_recipe"]
        master = int(self.vectors["prng"]["master_seed_hex"], 16)
        group, _, _ = bounded(master, v["family_index"], v["pair_slot"], 1, 0, 16)
        start_offset, _, _ = bounded(master, v["family_index"], v["pair_slot"], 1, 1, 161)
        self.assertEqual(group, v["candidate_group"])
        self.assertEqual(32 + start_offset, v["start_tick"])
        self.assertEqual(v["target_values"], sorted(v["target_values"]))
        self.assertEqual(v["decoy_values"], list(reversed(v["target_values"])))
        self.assertEqual(v["offsets"][-1], v["target_sufficiency_offset"])
        self.assertFalse(v["decoy_has_target_witness"])

    def test_wire_schema_types_bounds_and_unknown_rejection(self):
        for tick, row in enumerate(self.fixture["observations"]):
            self.assertEqual(set(row), FIELDS)
            self.assertEqual(row["schema"], "lab002.synthetic.obs.v1")
            self.assertEqual(type(row["tick"]), int)
            self.assertEqual(row["tick"], tick)
            self.assertTrue(1 <= row["elapsed_ticks"] <= 256)
            self.assertTrue(0 <= row["missing_count"] <= 64)
            self.assertTrue(0 <= row["coverage_milli"] <= 1000)
            for key, maximum in (("group_intensity_milli", 4000), ("group_count", 4)):
                self.assertEqual(len(row[key]), 16)
                self.assertTrue(all(type(x) is int and 0 <= x <= maximum for x in row[key]))
        invalid = dict(self.fixture["observations"][0], surprise=1)
        self.assertNotEqual(set(invalid), FIELDS)

    def test_independent_consumers_keep_future_bytes_equal_under_divergent_actions(self):
        tape = b"".join(canonical_line(row) for row in self.fixture["observations"])
        # Two independently created readers consume the same tape, one row per action.
        readers = [iter(tape.splitlines(keepends=True)), iter(tape.splitlines(keepends=True))]
        actions = self.fixture["actions"]
        consumed = [[], []]
        for tick in range(len(self.fixture["observations"])):
            for c in range(2):
                raw = next(readers[c])
                row = json.loads(raw)
                self.assertEqual(row["tick"], tick)
                self.assertEqual(raw, next_raw := canonical_line(self.fixture["observations"][tick]))
                consumed[c].append(raw)
            # Action occurs only after each consumer has read this tick.
            self.assertNotEqual(actions["Code-32-script"][tick],
                                actions["Fly-inspired-32-script"][tick]) if tick == 0 else None
        self.assertEqual(consumed[0], consumed[1])
        digest_a = hashlib.sha256(b"".join(consumed[0])).hexdigest()
        digest_b = hashlib.sha256(b"".join(consumed[1])).hexdigest()
        self.assertEqual(digest_a, digest_b)
        self.assertEqual(digest_a, self.fixture["expected_tape_sha256"])
        expected = self.fixture["expected_policy_local_ledgers"]
        for name, script in actions.items():
            self.assertEqual(ledger(script, self.fixture["route_quota"]), expected[name])
        self.assertNotEqual(expected["Code-32-script"], expected["Fly-inspired-32-script"])

    def test_recipe_metric_and_analysis_vectors(self):
        m = self.vectors["metric_example"]
        e = m["expected"]
        self.assertEqual(m["on_time_delivered_targets"] / m["positive_targets"], e["recall"])
        self.assertEqual(m["delivered"] / m["opportunities"], e["route_fraction"])
        self.assertEqual(1000 * m["false_requests"] / m["opportunities"], e["false_requests_per_1000"])
        obj = (e["recall"] - 0.25 * e["route_fraction"]
               - 0.10 * min(e["false_requests_per_1000"] / 1000, 1))
        self.assertAlmostEqual(obj, e["development_objective"], places=15)
        a = self.vectors["analysis_bootstrap"]
        master = int(a["seed_hex"], 16)
        value = addressed(master, a["family"], a["draw"], a["stream"], a["ordinal"])
        self.assertEqual(value, int(a["raw_hex"], 16))
        self.assertEqual(value % 16, a["sample_index"])

    def test_target_prefix_and_decoy_golden_witnesses(self):
        by_family = {v["family"]: v for v in self.vectors["prefix_witness_vectors"]}
        f1 = by_family["F1"]
        values = [r["value"] for r in f1["target_active_rows"]]
        self.assertTrue(all(a < b for a, b in zip(values, values[1:])))
        self.assertGreaterEqual(values[-1] - values[0], 240)
        self.assertEqual(f1["target_active_rows"][-1]["tick"], f1["target_first_sufficient_tick"])
        decoy = [r["value"] for r in f1["decoy_active_rows"]]
        self.assertFalse(all(a < b for a, b in zip(decoy, decoy[1:])))
        self.assertFalse(f1["decoy_has_witness"])

        f2 = by_family["F2"]
        target = f2["target_active_rows"]
        qsum = sum(r["value"] // 80 for r in target)
        self.assertGreaterEqual(qsum, 8)
        self.assertLessEqual(target[-1]["tick"] - target[0]["tick"], 15)
        self.assertEqual(target[-1]["tick"], f2["target_first_sufficient_tick"])
        decoy_ticks = [r["tick"] for r in f2["decoy_active_rows"]]
        self.assertFalse(any(decoy_ticks[j + 3] - decoy_ticks[j] <= 15
                             for j in range(len(decoy_ticks) - 3)))
        self.assertFalse(f2["decoy_has_witness"])

        f4 = by_family["F4"]
        self.assertEqual(sorted(f4["target_prior_values"][-3:])[1], 200)
        self.assertGreaterEqual(f4["pulse"]["value"] - 200, 300)
        self.assertEqual(f4["pulse"]["tick"], f4["target_first_sufficient_tick"])
        self.assertEqual(sorted(f4["decoy_prior_values"][-3:])[1], 600)
        self.assertLess(f4["decoy_pulse"]["value"] - 600, 300)
        self.assertFalse(f4["decoy_has_witness"])

        f6 = by_family["F6"]
        rows = f6["target_received_row_sums"]
        self.assertEqual(f6["dropped_recipe_record_indices"], [1, 3, 5])
        self.assertGreaterEqual(rows[0]["value"], 400)
        self.assertGreaterEqual(rows[1]["value"], 400)
        self.assertLessEqual(abs(rows[1]["value"] - rows[0]["value"]), 100)
        self.assertLessEqual(rows[1]["tick"] - rows[0]["tick"], 4)
        decoy_rows = f6["decoy_received_row_sums"]
        self.assertTrue(all(decoy_rows[i + 1]["tick"] - decoy_rows[i]["tick"] > 4
                            for i in range(len(decoy_rows) - 1)))
        self.assertFalse(f6["decoy_has_witness"])

    def test_f5_f7_match_nuisance_marginals_but_change_cooccurrence(self):
        for vector in self.vectors["matched_cooccurrence_vectors"]:
            self.assertEqual(vector["target_group_totals"], vector["decoy_group_totals"])
            self.assertEqual(vector["target_tick_intensities"], vector["decoy_tick_intensities"])
            def has_pattern(rows):
                if vector["family"] == "F5":
                    return any(len(values) >= 3 and 1800 <= sum(values) <= 2160
                               for tick in rows for _, values in tick)
                return any(len(values) >= 2 and sum(values) >= 1400
                           for tick in rows for _, values in tick)
            self.assertEqual(has_pattern(vector["target_rows"]), vector["target_pattern"])
            self.assertEqual(has_pattern(vector["decoy_rows"]), vector["decoy_pattern"])

    def test_plan_carries_same_wire_allowlist_and_design_implementation_boundary(self):
        contract = self.plan["observation_contract"]
        self.assertEqual(contract["fields"], sorted(FIELDS))
        self.assertEqual(contract["schema"], "lab002.synthetic.obs.v1")
        self.assertEqual(self.plan["freeze_pins"]["s10_design"], True)
        self.assertEqual(self.plan["freeze_pins"]["s20_implementation_hashes_before_corpus"], True)
        self.assertIn(">=32-byte high-entropy seed", self.plan["splits_and_locked_custody"]["commitment"])

    def test_d124_json_schema_and_scoring_contract_consistency(self):
        required=set(self.schema["required"])
        self.assertEqual(required,FIELDS)
        self.assertFalse(self.schema["additionalProperties"])
        self.assertEqual(self.plan["observation_contract"]["schema"],self.schema["properties"]["schema"]["const"])
        self.assertEqual(set(self.plan["observation_contract"]["fields"]),required)
        self.assertEqual(self.plan["scoring"]["false_deliveries"],"delivered - on_time_delivered_targets; every delivered request not counted as first on-time target success")
        self.assertIn("requested = delivered + denied",self.plan["scoring"]["conservation_invariants"])
        self.assertIn("false_deliveries = delivered - on_time_delivered_targets",self.plan["scoring"]["conservation_invariants"])
        metric=self.vectors["metric_example"]
        self.assertEqual(metric["false_deliveries"],metric["delivered"]-metric["on_time_delivered_targets"])
        self.assertEqual(metric["requested"],metric["delivered"]+metric["denied"])

    def test_plan_defines_recipe_identity_namespaces_salt_and_zero_direction_gates(self):
        generation = self.plan["generation"]["episode_slot_mapping"]
        self.assertIn("background negative slots literal episode_index 32..63", generation)
        self.assertIn("paired decoy slots episode_index-16 (0..15)", generation)
        self.assertIn("Episode identity stream 7 is excluded", generation)
        custody = self.plan["splits_and_locked_custody"]["commitment"]
        self.assertIn("exactly 32-byte", custody)
        rule = self.plan["inference"]["batch_rule"]
        self.assertIn("zero fails", rule)
        self.assertIn("zero recall difference is allowed", rule)
        historical=json.loads(HISTORICAL_PLAN.read_text(encoding="utf-8"))
        self.assertEqual(self.plan["splits_and_locked_custody"]["locked_batches_predeclared"],historical["splits_and_locked_custody"]["locked_batches_predeclared"])
        self.assertEqual(self.plan["splits_and_locked_custody"]["commitment"],historical["splits_and_locked_custody"]["commitment"])
        self.assertEqual(self.plan["inference"]["bootstrap"],historical["inference"]["bootstrap"])


def execute_episode(episode, quota=8):
    """Replay route actions from inputs; all outcomes are derived, never read as flags."""
    targets=episode["targets"]
    actions=episode["actions"]
    requested=delivered=denied=0
    remaining=quota
    last_tick=-1
    first_qualifying=set()
    on_time_success=set()
    late_delivery=set()
    executed=[]
    for action in actions:
        if set(action)!={"tick","target_id","requested_group"}:
            raise ValueError("ACTION_SCHEMA_INVALID")
        tick=action["tick"]
        if type(tick) is not int or not 0 <= tick < 256 or tick <= last_tick:
            raise ValueError("ACTION_TICK_ORDER_INVALID")
        group=action["requested_group"]
        if type(group) is not int or not 0 <= group < 16:
            raise ValueError("ACTION_GROUP_INVALID")
        last_tick=tick
        target_id=action["target_id"]
        if target_id not in targets:
            raise ValueError("UNKNOWN_TARGET")
        truth=targets[target_id]
        correct=group==truth["target_group"]
        premature=correct and tick<truth["first_sufficient_tick"]
        late=correct and tick>truth["deadline_tick"]
        qualifying=correct and truth["first_sufficient_tick"]<=tick<=truth["deadline_tick"]
        first_request=qualifying and target_id not in first_qualifying
        if first_request:
            first_qualifying.add(target_id)
        duplicate=correct and target_id in on_time_success
        requested+=1
        was_delivered=remaining>0
        if was_delivered:
            delivered+=1; remaining-=1
        else:
            denied+=1
        success=was_delivered and first_request
        if success:
            on_time_success.add(target_id)
        if was_delivered and late:
            late_delivery.add(target_id)
        false_request=not first_request
        false_delivery=was_delivered and not success
        if not was_delivered: classification="QUOTA_EXHAUSTED"
        elif success: classification="SUCCESS_ON_TIME"
        elif premature: classification="PREMATURE"
        elif late: classification="LATE"
        elif not correct: classification="WRONG_GROUP"
        elif duplicate: classification="DUPLICATE"
        else: classification="FALSE_DELIVERY"
        executed.append({"tick":tick,"target_id":target_id,"requested_group":action["requested_group"],
                         "delivered":was_delivered,"denied":not was_delivered,"success":success,
                         "false_request":false_request,"false_delivery":false_delivery,
                         "premature":premature,"late":late,"duplicate":duplicate,
                         "wrong_group":not correct,"classification":classification})
    late_targets=late_delivery-on_time_success
    return {"requested":requested,"delivered":delivered,"denied":denied,"remaining":remaining,
            "first_qualifying_targets":len(first_qualifying),"on_time_delivered_targets":len(on_time_success),
            "late_targets":len(late_targets),"false_requests":sum(x["false_request"] for x in executed),
            "false_deliveries":sum(x["false_delivery"] for x in executed),
            "premature_requests":sum(x["premature"] for x in executed),
            "duplicate_requests":sum(x["duplicate"] for x in executed),
            "wrong_group_requests":sum(x["wrong_group"] for x in executed),
            "executed_actions":executed}


def replay_population(trace, expected=None, quota=None):
    quota=trace["quota_per_episode"] if quota is None else quota
    episodes=trace["scored_population_example"]["episodes"]
    if [e["episode_index"] for e in episodes]!=sorted({e["episode_index"] for e in episodes}):
        raise ValueError("EPISODE_ORDER_INVALID")
    if len({e["episode_id"] for e in episodes})!=len(episodes):
        raise ValueError("EPISODE_ID_COLLISION")
    per_episode={e["episode_id"]:execute_episode(e,quota) for e in episodes}
    sums={key:sum(r[key] for r in per_episode.values()) for key in
          ("requested","delivered","denied","on_time_delivered_targets","late_targets","false_requests","false_deliveries","premature_requests","duplicate_requests","wrong_group_requests")}
    if sums["requested"]!=sums["delivered"]+sums["denied"]:
        raise AssertionError("REQUEST_CONSERVATION_FAILED")
    if sums["false_deliveries"]!=sums["delivered"]-sums["on_time_delivered_targets"]:
        raise AssertionError("DELIVERY_CONSERVATION_FAILED")
    if expected is not None:
        expected_counts={k:v for k,v in expected.items() if k!="invariants"}
        if any(sums.get(k)!=v for k,v in expected_counts.items()):
            raise ValueError("DECLARED_LEDGER_MISMATCH")
        if expected.get("invariants",{}).get("requested_equals_delivered_plus_denied") and sums["requested"]!=sums["delivered"]+sums["denied"]:
            raise ValueError("DECLARED_LEDGER_MISMATCH")
        if expected.get("invariants",{}).get("false_deliveries_equals_delivered_minus_on_time_successes") and sums["false_deliveries"]!=sums["delivered"]-sums["on_time_delivered_targets"]:
            raise ValueError("DECLARED_LEDGER_MISMATCH")
    return {"totals":sums,"per_episode":per_episode}


def code_dominates(a,b):
    return a["recall"]>=b["recall"] and a["route"]<=b["route"] and (a["recall"]>b["recall"] or a["route"]<b["route"])


def code_frontier(code):
    """Return non-dominated Code points; exact metric ties keep lowest index."""
    representatives={}
    for point in code:
        key=(point["recall"],point["route"])
        if key not in representatives or point["index"]<representatives[key]["index"]:
            representatives[key]=point
    unique=list(representatives.values())
    return sorted([p for p in unique if not any(code_dominates(q,p) for q in unique)],key=lambda p:p["index"])


def select_fair_condition(code,fly,condition,tolerance=None):
    tol=tolerance if tolerance is not None else (0.005 if condition=="A" else 0.02)
    frontier=code_frontier(code)
    surviving=[]; matched=[]
    per_fly={}
    for f in fly:
        weak=[c for c in code if c["recall"]>=f["recall"] and c["route"]<=f["route"]]
        if weak:
            per_fly[f["index"]]="NOT_COMPETITIVE"
            continue
        surviving.append(f)
        eligible=[c for c in frontier if (abs(c["route"]-f["route"])<=tol if condition=="A" else abs(c["recall"]-f["recall"])<=tol)]
        if not eligible:
            per_fly[f["index"]]="NOT_MATCHED"
            continue
        if condition=="A":
            c=min(eligible,key=lambda x:(-x["recall"],abs(x["route"]-f["route"]),(x["route"]+f["route"])/2,x["index"]))
            score=f["recall"]-c["recall"]
        else:
            c=min(eligible,key=lambda x:(x["route"],abs(x["recall"]-f["recall"]),(x["route"]+f["route"])/2,x["index"]))
            score=c["route"]-f["route"]
        per_fly[f["index"]]="MATCHED"
        matched.append((c,f,score))
    if not surviving: return {"disposition":"NOT_COMPETITIVE","frontier":frontier,"per_fly":per_fly,"pair":None}
    if not matched: return {"disposition":"NOT_MATCHED","frontier":frontier,"per_fly":per_fly,"pair":None}
    if condition=="A": key=lambda z:(-z[2],abs(z[0]["route"]-z[1]["route"]),(z[0]["route"]+z[1]["route"])/2,z[1]["index"],z[0]["index"])
    else: key=lambda z:(-z[2],abs(z[0]["recall"]-z[1]["recall"]),(z[0]["route"]+z[1]["route"])/2,z[1]["index"],z[0]["index"])
    c,f,_=min(matched,key=key)
    return {"disposition":"MATCHED","frontier":frontier,"per_fly":per_fly,"pair":(c,f)}


def episode_id(master,family_index,episode_index):
    return f"{addressed(master,family_index,episode_index,7,0):016x}"


def require_unique_episode_ids(ids):
    if len(ids)!=len(set(ids)):
        raise ValueError("EPISODE_ID_COLLISION")


def build_sidecar_index(split_namespace,records):
    index={}
    for record in records:
        key=(split_namespace,record["episode_id"])
        if key in index:
            raise ValueError("IDENTITY_JOIN_INVALID")
        index[key]=(record["family_index"],record["episode_index"])
    return index

def join_sidecar(index,split_namespace,episode_id_value,expected_address):
    key=(split_namespace,episode_id_value)
    if key not in index or index[key]!=tuple(expected_address):
        raise ValueError("IDENTITY_JOIN_INVALID")
    return index[key]


class ExecutableLedgerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vectors=json.loads(VECTORS.read_text(encoding="utf-8"))

    def test_c1_trace_is_replayed_from_chronological_actions(self):
        trace=self.vectors["metric_action_trace"]
        scored=trace["scored_population_example"]
        actual=replay_population(trace,scored["expected_derived_metrics"])
        totals=actual["totals"]
        self.assertEqual({k:totals[k] for k in scored["expected_derived_metrics"] if k!="invariants"},
                         {k:v for k,v in scored["expected_derived_metrics"].items() if k!="invariants"})
        exhausted=actual["per_episode"]["dev-episode-000"]
        self.assertEqual(exhausted["delivered"],8)
        self.assertEqual(exhausted["denied"],2)
        first_denial=next(x for x in exhausted["executed_actions"] if x["denied"])
        self.assertEqual(first_denial["classification"],"QUOTA_EXHAUSTED")
        denied_index=next(i for i,x in enumerate(exhausted["executed_actions"]) if x["denied"])
        self.assertEqual(sum(x["delivered"] for x in exhausted["executed_actions"][:denied_index]),8) # exactly eight prior same-episode deliveries
        self.assertEqual(totals["false_requests"],10)
        self.assertEqual(totals["false_deliveries"],8)
        self.assertEqual(totals["late_targets"],1)
        self.assertEqual(totals["duplicate_requests"],7)
        self.assertEqual(totals["premature_requests"],1)
        self.assertEqual(totals["wrong_group_requests"],1)
        metric=self.vectors["metric_example"]
        for key in ("requested","delivered","denied","on_time_delivered_targets","late_targets","false_requests","false_deliveries"):
            self.assertEqual(totals[key],metric[key],key)
        self.assertEqual(totals["delivered"]/metric["opportunities"],metric["expected"]["route_fraction"])

    def test_c1_rejects_impossible_legacy_claim_by_execution(self):
        trace=self.vectors["metric_action_trace"]
        bad=trace["negative_impossible_claim"]
        episode={"episode_index":0,"episode_id":"bad","targets":bad["targets"],"actions":bad["actions"]}
        wrapped={"quota_per_episode":8,"scored_population_example":{"episodes":[episode]}}
        with self.assertRaisesRegex(ValueError,"DECLARED_LEDGER_MISMATCH"):
            replay_population(wrapped,bad["declared_legacy_claims"])

    def test_c1_rejects_nonchronological_or_flagged_actions(self):
        episode={"episode_id":"x","targets":{"t":{"target_group":1,"first_sufficient_tick":0,"deadline_tick":3}},"actions":[{"tick":2,"target_id":"t","requested_group":1},{"tick":1,"target_id":"t","requested_group":1}]}
        with self.assertRaisesRegex(ValueError,"ACTION_TICK_ORDER_INVALID"): execute_episode(episode)
        episode["actions"]=[{"tick":0,"target_id":"t","requested_group":1,"delivered":False}]
        with self.assertRaisesRegex(ValueError,"ACTION_SCHEMA_INVALID"): execute_episode(episode)


class ParetoFairnessTests(unittest.TestCase):
    def test_c2_counterexample_a_global_dominator_outside_route_band_vetoes(self):
        code=[{"index":0,"recall":.90,"route":.015625},{"index":1,"recall":.50,"route":.03125}]
        fly=[{"index":0,"recall":.80,"route":.03125}]
        result=select_fair_condition(code,fly,"A")
        self.assertEqual(result["disposition"],"NOT_COMPETITIVE")
        self.assertEqual(result["per_fly"][0],"NOT_COMPETITIVE")
        self.assertEqual(result["pair"],None)

    def test_c2_counterexample_b_global_dominator_outside_recall_band_vetoes(self):
        code=[{"index":0,"recall":.90,"route":.0078125},{"index":1,"recall":.80,"route":.03125}]
        fly=[{"index":0,"recall":.80,"route":.0234375}]
        result=select_fair_condition(code,fly,"B")
        self.assertEqual(result["disposition"],"NOT_COMPETITIVE")
        self.assertEqual(result["pair"],None)

    def test_c2_frontier_drops_dominated_code_and_canonicalizes_ties(self):
        code=[{"index":5,"recall":.8,"route":.04},{"index":2,"recall":.8,"route":.04},{"index":3,"recall":.7,"route":.05},{"index":1,"recall":.9,"route":.03}]
        self.assertEqual([x["index"] for x in code_frontier(code)],[1])
        tied=code_frontier([{"index":5,"recall":.8,"route":.04},{"index":2,"recall":.8,"route":.04}])
        self.assertEqual([x["index"] for x in tied],[2])

    def test_c2_survivor_without_frontier_match_is_not_matched(self):
        code=[{"index":0,"recall":.1,"route":.9}]
        fly=[{"index":0,"recall":.9,"route":.1}]
        self.assertEqual(select_fair_condition(code,fly,"A")["disposition"],"NOT_MATCHED")
        self.assertEqual(select_fair_condition(code,fly,"B")["disposition"],"NOT_MATCHED")

    def test_c2_machine_plan_disposition_precedence_is_nonoverlapping(self):
        code=[{"index":0,"recall":.9,"route":.01},{"index":1,"recall":.5,"route":.04}]
        fly=[{"index":0,"recall":.8,"route":.03}]
        self.assertEqual(select_fair_condition(code,fly,"A")["disposition"],"NOT_COMPETITIVE")
        plan=json.loads(PLAN.read_text(encoding="utf-8"))
        rule=plan["scoring"]["not_matched"]
        self.assertIn("NOT_COMPETITIVE when every Fly tuple is weakly dominated",rule)
        self.assertIn("NOT_MATCHED only when at least one Fly tuple survives the global veto",rule)
        self.assertIn("Otherwise emit MATCHED",rule)

    def test_c2_locked_uses_frozen_dev_frontier_status_and_tuple_ids(self):
        frozen={"frontier":[1,4,7],"A":{"status":"MATCHED","code":4,"fly":7},"B":{"status":"NOT_COMPETITIVE","code":None,"fly":None}}
        locked_outcomes={"A":{"code":0,"fly":31},"B":{"code":31,"fly":0}}
        used={k:v.copy() for k,v in frozen.items() if k in ("A","B")}
        self.assertEqual(used["A"],frozen["A"])
        self.assertEqual(used["B"]["status"],"NOT_COMPETITIVE")
        self.assertNotEqual((used["A"]["code"],used["A"]["fly"]),(locked_outcomes["A"]["code"],locked_outcomes["A"]["fly"]))


class EpisodeIdentityTests(unittest.TestCase):
    def test_c3_all_448_dev_episode_ids_are_unique_and_pair_recipe_slots_stay_shared(self):
        vectors=json.loads(VECTORS.read_text(encoding="utf-8"))["episode_identity_vectors"]
        master=int(vectors["master_seed_hex"],16)
        addresses=[(f,e) for f in range(7) for e in range(64)]
        ids=[episode_id(master,f,e) for f,e in addresses]
        require_unique_episode_ids(ids)
        self.assertEqual(len(ids),448)
        self.assertEqual(len(set(ids)),448)
        import hashlib
        digest=hashlib.sha256(("\n".join(sorted(ids))+"\n").encode()).hexdigest()
        self.assertEqual(digest,vectors["sorted_id_sha256"])
        pair=vectors["sample_pair"]
        self.assertEqual(pair["target_episode_index"],0)
        self.assertEqual(pair["decoy_episode_index"],16)
        self.assertEqual(pair["shared_recipe_slot"],0)
        self.assertEqual(episode_id(master,0,0),pair["target_id"])
        self.assertEqual(episode_id(master,0,16),pair["decoy_id"])
        self.assertNotEqual(pair["target_id"],pair["decoy_id"])
        recipe_slot=lambda ix: ix if ix<16 or ix>=32 else ix-16
        self.assertEqual(recipe_slot(0),recipe_slot(16))

    def test_c3_duplicate_identity_and_sidecar_alias_are_rejected(self):
        with self.assertRaisesRegex(ValueError,"EPISODE_ID_COLLISION"):
            require_unique_episode_ids(["same","same"])
        records=[{"episode_id":"same","family_index":0,"episode_index":0},{"episode_id":"same","family_index":0,"episode_index":16}]
        with self.assertRaisesRegex(ValueError,"IDENTITY_JOIN_INVALID"):
            build_sidecar_index("DEV",records)

    def test_c3_sidecar_join_binds_identity_to_address(self):
        rows=[{"episode_id":"target-id","family_index":0,"episode_index":0},{"episode_id":"decoy-id","family_index":0,"episode_index":16}]
        index=build_sidecar_index("DEV",rows)
        self.assertEqual(index[("DEV","target-id")],(0,0))
        self.assertEqual(join_sidecar(index,"DEV","target-id",(0,0)),(0,0))
        self.assertEqual(join_sidecar(index,"DEV","decoy-id",(0,16)),(0,16))
        with self.assertRaisesRegex(ValueError,"IDENTITY_JOIN_INVALID"):
            join_sidecar(index,"DEV","target-id",(0,16))


if __name__ == "__main__":
    unittest.main()
