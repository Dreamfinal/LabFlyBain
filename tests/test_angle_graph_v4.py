from __future__ import annotations

import hashlib
import unittest

from labflybain.angle_graph_v4 import EventGraphV4


def record(number: int, tick: str, title: str, source: str = "news.example") -> dict[str, object]:
    return {
        "record_id": hashlib.sha256(f"graph-v4-{number}".encode()).hexdigest(),
        "observed_at_utc": tick,
        "source": source,
        "title": title,
        "url": f"https://{source}/story/{number}",
        "text": None,
    }


class EventGraphV4Tests(unittest.TestCase):
    def test_numeric_and_passive_share_trades_are_ownership_not_market(self) -> None:
        graph = EventGraphV4()
        graph.ingest([
            record(209, "2024-01-01T00:00:00Z", "Acme Financial Partners buys 123 shares of Google"),
            record(210, "2024-01-01T00:00:00Z", "Intel shares bought by Example Capital"),
        ], tick=0)
        self.assertEqual(len(graph.events), 2)
        for event in graph.events:
            self.assertIn("ownership", event.roles)
            self.assertFalse(event.roles & {"financial", "market", "investment", "partnership"})

    def test_share_trade_with_actual_earnings_fact_retains_financial_role(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(211, "2024-01-01T00:00:00Z", "Example Capital buys 123 shares of Google after earnings outlook")], tick=0)
        self.assertIn("ownership", graph.events[0].roles)
        self.assertIn("financial", graph.events[0].roles)

    def test_generic_actor_product_roles_without_fact_bridge_are_rejected(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(201, "2024-01-01T00:00:00Z", "Acme Systems unveils AI hardware for mining")], tick=0)
        graph.ingest([record(202, "2024-01-01T00:15:00Z", "Acme Systems releases streaming content for schools")], tick=1)
        self.assertEqual(len(graph.events), 2)
        self.assertFalse(graph.candidates)

    def test_same_actor_content_releases_need_more_than_role_compatibility(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(203, "2024-01-01T00:00:00Z", "Acme Media releases movie about mountains")], tick=0)
        graph.ingest([record(204, "2024-01-01T00:15:00Z", "Acme Media launches streaming series about oceans")], tick=1)
        self.assertEqual(len(graph.events), 2)
        self.assertFalse(graph.candidates)

    def test_topic_supported_actor_product_relation_remains_eligible(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(205, "2024-01-01T00:00:00Z", "Acme Systems unveils AI hardware for mining")], tick=0)
        graph.ingest([record(206, "2024-01-01T00:15:00Z", "Acme Systems launches cloud software for mining")], tick=1)
        self.assertEqual(len(graph.events), 2)
        self.assertTrue(graph.candidates)

    def test_comparison_and_conditional_howto_do_not_become_product_events(self) -> None:
        graph = EventGraphV4()
        graph.ingest([
            record(207, "2024-01-01T00:00:00Z", "Galaxy S24 vs Pixel 8"),
            record(208, "2024-01-01T00:00:00Z", "Your Android phone could have a macro camera - how to find out"),
        ], tick=0)
        self.assertFalse(graph.events)

    def test_company_name_alone_does_not_make_unrelated_edge(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(1, "2024-01-01T00:00:00Z", "Boeing launches employee art contest")], tick=0)
        graph.ingest([record(2, "2024-01-01T00:15:00Z", "Boeing stock shares fall after weak outlook")], tick=1)
        # The roleless art headline is rejected rather than becoming a giant
        # Boeing component through actor identity alone.
        self.assertEqual(len(graph.candidates), 0)

    def test_specific_object_cross_actor_creates_multiple_editorial_lenses(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(1, "2024-01-01T00:00:00Z", "FAA restricts Boeing 737 MAX production")], tick=0)
        graph.ingest([record(2, "2024-01-01T00:15:00Z", "Akasa orders 737 MAX aircraft for customer growth", "two.example")], tick=1)
        families = {candidate.lens_family for candidate in graph.candidates.values()}
        self.assertEqual(len(families), 1)
        self.assertTrue(families & {"capacity", "decision", "stakeholder", "expectations", "contrast", "mechanism"})

    def test_three_event_chain_is_created_only_when_new_dimension_is_added(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(1, "2024-01-01T00:00:00Z", "FAA restricts Boeing 737 MAX production")], tick=0)
        graph.ingest([record(2, "2024-01-01T00:15:00Z", "Akasa orders 737 MAX aircraft for customer growth", "two.example")], tick=1)
        graph.ingest([record(3, "2024-01-01T00:30:00Z", "Boeing 737 MAX delivery shortage raises airline costs", "three.example")], tick=2)
        triplets = [candidate for candidate in graph.candidates.values() if len(candidate.events) == 3]
        self.assertTrue(triplets)
        self.assertTrue(all(candidate.lens_family in {"system_chain", "stakeholder_chain", "contrast_chain"} for candidate in triplets))
        by_events = {}
        for candidate in triplets:
            event_key = tuple(sorted(event.record_id for event in candidate.events))
            by_events.setdefault(event_key, []).append(candidate)
        self.assertTrue(all(len(items) == 1 for items in by_events.values()))

    def test_actor_only_role_pair_edges_are_bounded_per_new_event(self) -> None:
        graph = EventGraphV4(actor_edge_cap_per_role=2)
        t0, t1 = "2024-01-01T00:00:00Z", "2024-01-01T00:15:00Z"
        financial = [
            "Intel reports quarterly revenue for foundry business",
            "Intel posts profit guidance for notebook division",
            "Intel forecasts earnings for data center segment",
            "Intel reports sales results for client computing unit",
            "Intel updates margin outlook for enterprise processors",
        ]
        graph.ingest([record(80 + i, t0, title, f"s{i}.example") for i, title in enumerate(financial)], tick=0)
        graph.ingest([record(90, t1, "Intel shares plunge after weak trading session", "market.example")], tick=1)
        edges = [
            edge for edge in graph._edges.values()
            if edge.bridge_kind == "actor" and set(edge.role_pair) == {"financial", "market"}
        ]
        self.assertLessEqual(len(edges), 2)
        self.assertGreater(graph.actor_edges_pruned, 0)

    def test_same_evidence_and_family_collapse_role_interpretations(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(70, "2024-01-01T00:00:00Z", "US Aviation Regulator Restricts Boeing 737 Max Aircraft Production")], tick=0)
        graph.ingest([record(71, "2024-01-01T00:15:00Z", "Boeing Max 9s are returning to the air starting Friday", "two.example")], tick=1)
        candidates = list(graph.candidates.values())
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0].lens_family, "decision")

    def test_whitelisted_actor_role_pair_does_not_require_topic_overlap(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(72, "2024-01-01T00:00:00Z", "Google cuts workforce jobs")], tick=0)
        graph.ingest([record(73, "2024-01-01T00:15:00Z", "Alphabet shares rise in market trading", "two.example")], tick=1)
        self.assertTrue(graph.candidates)
        self.assertTrue(any(set(candidate.role_labels) == {"market", "workforce"} for candidate in graph.candidates.values()))

    def test_same_actor_three_event_chain_survives_actor_bridge_guards(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(74, "2024-01-01T00:00:00Z", "AT&T outage causes service disruption")], tick=0)
        graph.ingest([record(75, "2024-01-01T00:15:00Z", "AT&T posts quarterly earnings results", "two.example")], tick=1)
        graph.ingest([record(76, "2024-01-01T00:30:00Z", "AT&T vs Verizon analysts highlight competition", "three.example")], tick=2)
        triplets = [candidate for candidate in graph.candidates.values() if len(candidate.events) == 3]
        self.assertTrue(triplets)
        self.assertTrue(any({"financial", "reliability", "competition"} <= set(candidate.role_labels) for candidate in triplets))

    def test_curated_actor_portfolio_pair_allows_distinct_models(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(72, "2024-01-01T00:00:00Z", "Intel launches X100 processor product")], tick=0)
        graph.ingest([record(73, "2024-01-01T00:15:00Z", "Intel Z200 shares fall after weak outlook", "two.example")], tick=1)
        candidates = list(graph.candidates.values())
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0].role_labels, ("market", "product"))

    def test_different_venues_need_more_than_actor_distribution_availability(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(74, "2024-01-01T00:00:00Z", "Disney opens new Paris hotel")], tick=0)
        graph.ingest([record(75, "2024-01-01T00:15:00Z", "Disney closes Country Bear attraction for transformation", "two.example")], tick=1)
        candidates = list(graph.candidates.values())
        self.assertEqual(len(candidates), 0)

    def test_exact_duplicate_headline_does_not_multiply_candidates(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(1, "2024-01-01T00:00:00Z", "Intel reports weak earnings outlook")], tick=0)
        before = len(graph.events)
        graph.ingest([record(2, "2024-01-01T00:15:00Z", "Intel reports weak earnings outlook", "mirror.example")], tick=1)
        self.assertEqual(len(graph.events), before)
        self.assertEqual(graph.exact_duplicates, 1)


    def test_actor_alias_does_not_leak_back_as_topic_bridge(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(40, "2024-01-01T00:00:00Z", "Alphabet reports weak earnings outlook")], tick=0)
        graph.ingest([record(41, "2024-01-01T00:15:00Z", "Google shares fall after outlook", "two.example")], tick=1)
        self.assertTrue(graph.events)
        self.assertTrue(all("alphabet" not in event.topics for event in graph.events))


    def test_generic_topic_words_do_not_form_bridges(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(50, "2024-01-01T00:00:00Z", "ChatGPT vs Google Bard: which AI solution is best?")], tick=0)
        graph.ingest([record(51, "2024-01-01T00:15:00Z", "Samsung Galaxy vs Google Pixel: which phone is best?", "two.example")], tick=1)
        self.assertFalse(any("topic:best" in candidate.bridge_labels for candidate in graph.candidates.values()))

    def test_fund_name_capital_does_not_imply_corporate_investment(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(52, "2024-01-01T00:00:00Z", "Capital Insight Partners raises stock holdings in Alphabet")], tick=0)
        self.assertTrue(graph.events)
        self.assertNotIn("investment", graph.events[0].roles)

    def test_near_duplicate_headlines_do_not_multiply_events(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(53, "2024-01-01T00:00:00Z", "Intel shares plunge as chip maker falls further behind in AI race amid PC market hurdles")], tick=0)
        graph.ingest([record(54, "2024-01-01T00:15:00Z", "Intel share price: Intel plunges as chipmaker falls further behind in AI race amid PC market hurdles", "two.example")], tick=1)
        self.assertEqual(len(graph.events), 1)


    def test_institutional_holding_headline_does_not_become_investment_or_partnership(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(55, "2024-01-01T00:00:00Z", "Deroy & Devereaux Private Investment Counsel Inc. Trims Stock Holdings in Alphabet Inc. (NASDAQ:GOOGL)")], tick=0)
        self.assertTrue(graph.events)
        self.assertIn("ownership", graph.events[0].roles)
        self.assertNotIn("market", graph.events[0].roles)
        self.assertNotIn("investment", graph.events[0].roles)
        self.assertNotIn("partnership", graph.events[0].roles)
        self.assertNotIn("googl", graph.events[0].topics)


    def test_exchange_name_is_not_a_topic_bridge(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(56, "2024-01-01T00:00:00Z", "Alphabet Inc. (NASDAQ:GOOGL) receives average price target from analysts")], tick=0)
        graph.ingest([record(57, "2024-01-01T00:15:00Z", "Fund trims holdings in Alphabet Inc. (NASDAQ:GOOGL)", "two.example")], tick=1)
        self.assertTrue(all("nasdaq" not in event.topics for event in graph.events))
        self.assertFalse(any("topic:nasdaq" in candidate.bridge_labels for candidate in graph.candidates.values()))

    def test_same_money_amount_same_actor_is_near_duplicate_update(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(58, "2024-01-01T00:00:00Z", "Alaska Airlines demands Boeing reimburse a minimum $150 million in losses from 737 Max 9 scandal")], tick=0)
        graph.ingest([record(59, "2024-01-01T00:15:00Z", "Alaska Airlines says the grounding of some Boeing planes will cost the airline $150 million", "two.example")], tick=1)
        self.assertEqual(len(graph.events), 1)


    def test_plain_disney_does_not_match_disney_plus_streaming_alias(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(60, "2024-01-01T00:00:00Z", "Disneyland Paris opens a new five-star hotel")], tick=0)
        self.assertTrue(graph.events)
        self.assertNotIn("streaming", graph.events[0].object_names)

    def test_disney_plus_keeps_streaming_semantics(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(61, "2024-01-01T00:00:00Z", "Disney+ launches a new docuseries")], tick=0)
        self.assertTrue(graph.events)
        self.assertIn("streaming", graph.events[0].object_names)

    def test_pure_topic_never_becomes_a_bridge(self) -> None:
        graph = EventGraphV4()
        graph.ingest([record(62, "2024-01-01T00:00:00Z", "Intel reports January earnings growth")], tick=0)
        graph.ingest([record(63, "2024-01-01T00:15:00Z", "Intel January product launch expands availability", "two.example")], tick=1)
        self.assertFalse(any(
            any(label.startswith("topic:") for label in candidate.bridge_labels)
            for candidate in graph.candidates.values()
        ))


    def test_editorial_guide_and_comparison_titles_are_not_events(self) -> None:
        graph = EventGraphV4()
        graph.ingest([
            record(64, "2024-01-01T00:00:00Z", "How to Clear Cookies in Google Chrome"),
            record(65, "2024-01-01T00:00:00Z", "Samsung Galaxy S24 vs Google Pixel 8: which Android phone is best?", "two.example"),
            record(66, "2024-01-01T00:00:00Z", "What Intel and Nvidia Stock Investors Should Know About Recent Semiconductor Updates", "three.example"),
        ], tick=0)
        self.assertEqual(len(graph.events), 0)

    def test_same_tick_market_session_on_specific_object_dedups(self) -> None:
        graph = EventGraphV4()
        graph.ingest([
            record(67, "2024-01-01T00:00:00Z", "Stocks dip with inflation data on deck; Intel slumps"),
            record(68, "2024-01-01T00:00:00Z", "Wall Street mixed as inflation data offsets weak Intel forecast", "two.example"),
        ], tick=0)
        self.assertEqual(len(graph.events), 1)


if __name__ == "__main__":
    unittest.main()
