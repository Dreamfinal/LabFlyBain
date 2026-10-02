from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from .common import repo_root, sha256_file, write_json_atomic


REFERENCE_ROOT = (
    repo_root() / "data" / "processed" / "historical-core-v3-1" / "reference"
)
OUTPUT_PATH = (
    repo_root()
    / "experiments"
    / "LAB-001-market-loom"
    / "manifests"
    / "historical-core-v3-1-reference-labels.json"
)


@dataclass(frozen=True)
class StorySpec:
    split: str
    ticker: str
    story_id: str
    label: str
    headline: str
    url_pattern: str
    rationale: str


STORIES: tuple[StorySpec, ...] = (
    # Development — 2018-10-17
    StorySpec("development", "BA", "dev-ba-computing-org", "INVESTIGATE",
              "Boeing launches advanced computing and networks organization",
              r"(launches-new-organization|new-boeing-division|targets-ai-quantum|disruptive-computing)",
              "New strategic organization focused on advanced computing/AI/network technology."),
    StorySpec("development", "BA", "dev-ba-kc46-delay", "WRITE",
              "Boeing KC-46 tanker delivery misses October target",
              r"(tanker.*miss|kc-46.*miss|no-october-delivery|miss-delivery-deadline)",
              "Material defense-program schedule delay with multiple independent reports."),
    StorySpec("development", "BA", "dev-ba-freight-forecast", "INVESTIGATE",
              "Boeing forecasts global air-freight demand roughly doubling",
              r"(air-freight.*double|air-cargo.*double|surging-demand-for-freight|freight-demand-will-double)",
              "Demand forecast relevant to Boeing commercial-aircraft outlook."),
    StorySpec("development", "DIS", "dev-dis-ticket-pricing", "WRITE",
              "Disney World raises ticket and annual-pass pricing",
              r"(ticket-pricing|ticket-prices|raises-its-prices|raises-ticket-prices|price-increase-annual-pass|new-ticket-prices)",
              "Broad pricing change at a major parks business with direct revenue implications."),
    StorySpec("development", "GOOG", "dev-goog-eu-android-fees", "WRITE",
              "Google changes Android EU licensing and charges for app access",
              r"(charge.*android|android.*charge|eu.*android.*antitrust|google.*app.*europe|paying-for-google-apps|fees-to-hurt|app.*fee.*eu)",
              "Business-model response to EU antitrust ruling with OEM and revenue implications."),
    StorySpec("development", "GOOG", "dev-goog-china-search", "WRITE",
              "Google CEO defends exploring return to China / censored search project",
              r"(china.*censored|censored.*search|returning-china|search-engine-for-china|ceo.*china|potential-return-to-china)",
              "Strategic market-entry and regulatory/reputation issue."),
    StorySpec("development", "GOOG", "dev-goog-shopping-actions", "INVESTIGATE",
              "Google Shopping Actions expands with major retailers",
              r"(shopping-actions|best-buy-sephora-nike|join-google-shopping)",
              "Material commerce-platform partnership expansion."),
    StorySpec("development", "GOOG", "dev-goog-youtube-outage", "INVESTIGATE",
              "YouTube recovers from global outage",
              r"(youtube.*outage|youtube-back|buggy-youtube)",
              "Large consumer platform operational incident."),
    StorySpec("development", "WMT", "dev-wmt-profit-forecast", "WRITE",
              "Walmart trims profit forecast after Flipkart deal",
              r"(trims.*profit.*forecast|cuts-outlook|flipkart.*deal|profit-forecast)",
              "Forward earnings outlook change tied to major acquisition."),
    StorySpec("development", "WMT", "dev-wmt-advance-auto", "INVESTIGATE",
              "Walmart partners with Advance Auto Parts on online specialty store",
              r"(advance-auto|online-automotive-specialty)",
              "New commerce partnership expanding automotive offering."),
    StorySpec("development", "WMT", "dev-wmt-wind-investment", "INVESTIGATE",
              "Walmart expands wind-energy investment",
              r"(wind-energy|walmart.*wind|newest-investment.*wind)",
              "Material energy/procurement initiative with operating-cost implications."),
    StorySpec("development", "WMT", "dev-wmt-cashier-settlement", "INVESTIGATE",
              "Walmart reaches $65 million California cashier settlement",
              r"(cashier.*65-million|settle.*cashier|65-million.*walmart)",
              "Material litigation settlement."),

    # Tuning — 2019-08-21
    StorySpec("tuning", "BA", "tun-ba-max-return", "WRITE",
              "Boeing hires for 737 MAX return and targets early-Q4 resumption",
              r"(hiring.*737.*max|737-max.*resum|target.*737-max.*early|boeing.*hire.*grounded)",
              "Operational restart timing for the grounded 737 MAX."),
    StorySpec("tuning", "BA", "tun-ba-faa-sensor-risk", "WRITE",
              "FAA cites sensor-damage risk linked to Boeing crashes",
              r"(faa-cites-risk.*sensor|sensor.*linked.*boeing.*crash)",
              "Safety/regulatory development directly tied to 737 MAX crisis."),
    StorySpec("tuning", "BA", "tun-ba-kill-vehicle-cancel", "WRITE",
              "Pentagon ends Boeing kill-vehicle missile-defense contract",
              r"(pentagon.*cancel.*boeing.*missile|ends-boeing-kill-vehicle|kill-vehicle-contract.*technical|defense-boeing-kill-vehicle)",
              "Loss of major defense program because of technical problems."),
    StorySpec("tuning", "BA", "tun-ba-a10-contract", "WRITE",
              "Boeing wins roughly $999 million A-10 wing replacement contract",
              r"(999-million.*a-10|a-10.*wing.*contract|air-force-selects-boeing.*a-10)",
              "Large new defense contract award."),
    StorySpec("tuning", "BA", "tun-ba-embraer-jv", "INVESTIGATE",
              "Boeing-Embraer JV antitrust approval said on track",
              r"(embraer.*boeing.*jv.*antitrust|boeing-embraer-jv.*approval)",
              "Regulatory milestone for a strategic joint venture."),
    StorySpec("tuning", "BABA", "tun-baba-hk-listing-delay", "WRITE",
              "Alibaba postpones up to $15 billion Hong Kong listing",
              r"(postpones.*hong-kong|postponed.*hong-kong|delays.*listing|listing-delay|listing.*protests)",
              "Large capital-markets transaction delayed amid political unrest."),
    StorySpec("tuning", "DIS", "tun-dis-spiderman-deal", "WRITE",
              "Disney-Sony Spider-Man deal breaks down",
              r"(spider-man.*deal|sony.*disney.*deal|spiderman.*marvel|spider-man.*marvel)",
              "Material franchise/content-rights negotiation breakdown."),
    StorySpec("tuning", "FDX", "tun-fdx-delivery-robot", "INVESTIGATE",
              "FedEx delivery robot begins appearing in Memphis",
              r"(fedex-delivery-robot)",
              "Visible rollout/testing of autonomous last-mile delivery technology."),
    StorySpec("tuning", "GILD", "tun-gild-hiv-patents", "INVESTIGATE",
              "Gilead faces HIV prevention patent dispute involving HHS",
              r"(gilead.*patent|hiv.*patent|patents-hiv-aids-prevention)",
              "Potentially material intellectual-property dispute around HIV prevention."),
    StorySpec("tuning", "GOOG", "tun-goog-kazakhstan-cert", "WRITE",
              "Google, Apple and Mozilla block Kazakhstan surveillance certificate",
              r"(kazakh.*surveillance|kazakhstan.*spy|block-kazakh|kazakhstans-spy-certificate)",
              "Security/policy response affecting browser/platform trust."),
    StorySpec("tuning", "GOOG", "tun-goog-infosys-cloud", "INVESTIGATE",
              "Infosys expands strategic Google Cloud partnership",
              r"(infosys.*google-cloud|google-cloud.*infosys)",
              "Enterprise cloud partnership expansion."),
    StorySpec("tuning", "GOOG", "tun-goog-carrier-data", "INVESTIGATE",
              "Google cuts some Android phone data shared with wireless carriers",
              r"(cuts-some-android-phone-data|android-phone-data-for-wireless-carriers)",
              "Privacy/data-sharing policy change with carrier ecosystem implications."),
    StorySpec("tuning", "GOOG", "tun-goog-deepmind-leave", "WRITE",
              "DeepMind cofounder Mustafa Suleyman placed on leave",
              r"(deepmind.*leave|cofounder.*google.*ai.*leave|co-founder.*google.*ai.*leave)",
              "Senior leadership event at a strategically important AI unit."),
    StorySpec("tuning", "GOOG", "tun-goog-hangouts-delay", "INVESTIGATE",
              "Google delays classic Hangouts shutdown",
              r"(hangouts.*delay|delays.*hangouts|extends-life-of-classic-hangouts|hangouts-shutdown)",
              "Product migration timeline materially changed for enterprise users."),
    StorySpec("tuning", "WMT", "tun-wmt-tesla-lawsuit", "WRITE",
              "Walmart sues Tesla over solar-panel fires",
              r"(walmart.*sues.*tesla|tesla.*solar.*walmart|walmart.*solar.*fires|solar-panel.*fires)",
              "High-profile litigation alleging repeated fires at Walmart stores."),
    StorySpec("tuning", "WMT", "tun-wmt-gun-sales", "WRITE",
              "Walmart reevaluates gun sales amid petition and shootings",
              r"(walmart.*gun-sales|reevaluating.*guns|petition.*walmart.*gun|walmart.*firearms|end-gun-sales)",
              "Potential policy change affecting a sensitive retail category."),
    StorySpec("tuning", "WMT", "tun-wmt-cmo", "INVESTIGATE",
              "Walmart chief marketing officer reportedly departing",
              r"(chief-marketing-officer.*departing|walmart.*marketing.*officer)",
              "Senior executive departure."),

    # Holdout — 2020-02-18
    StorySpec("holdout", "BA", "hold-ba-aircanada-settlement", "WRITE",
              "Air Canada negotiates Boeing settlement over 737 MAX grounding",
              r"(air-canada.*settlement.*boeing|settlement-with-boeing)",
              "Financial liability/compensation negotiation tied to MAX grounding."),
    StorySpec("holdout", "BA", "hold-ba-max-debris", "WRITE",
              "Boeing finds debris in parked 737 MAX fuel tanks and orders inspections",
              r"(boeing.*debris|debris.*737|maxes-for-foreign-object-debris|fuel-tanks.*737)",
              "New quality-control issue affecting undelivered 737 MAX aircraft."),
    StorySpec("holdout", "FDX", "hold-fdx-philippines", "WRITE",
              "FedEx expands in Philippines while reducing China dependence",
              r"(fedex-expands-in-philippines)",
              "Network expansion and supply-chain diversification."),
    StorySpec("holdout", "GILD", "hold-gild-covid-trial", "WRITE",
              "Gilead COVID-19 drug trial in Wuhan faces recruitment delays",
              r"(covid-19-drug-trial.*delay|struggling-to-find-subjects|gilead.*coronavirus|gilead.*covid)",
              "Clinical-development execution risk for a closely watched antiviral."),
    StorySpec("holdout", "INTC", "hold-intc-connectivity-sale", "WRITE",
              "Intel in talks to sell connectivity unit to MaxLinear",
              r"(intel.*sell.*connectivity|connectivity-unit.*maxlinear|intel-in-talks-to-sell)",
              "Potential asset sale and portfolio restructuring."),
    StorySpec("holdout", "INTC", "hold-intc-horse-ridge", "INVESTIGATE",
              "Intel details Horse Ridge cryogenic quantum-control chip",
              r"(horse-ridge|cryogenic.*quantum)",
              "Strategic quantum-computing technology milestone."),
    StorySpec("holdout", "T", "hold-t-5g-markets", "WRITE",
              "AT&T adds 5G service in 13 more markets",
              r"(att.*13.*5g|adds-another-13-5g|5g-network.*13)",
              "Network rollout expansion."),
    StorySpec("holdout", "T", "hold-t-cyber-sharing", "INVESTIGATE",
              "AT&T, Singtel and Telefonica agree to share cybersecurity information",
              r"(att.*singtel.*telefonica.*cyber|singtel.*telefonica.*cyber)",
              "Strategic cross-carrier cybersecurity collaboration."),
    StorySpec("holdout", "GOOG", "hold-goog-stadia-expansion", "INVESTIGATE",
              "Google expands Stadia to many non-Pixel Android phones",
              r"(stadia.*non-google|stadia.*samsung|stadia.*android-phones|stadia.*additional-smartphones|stadia.*20.*android|stadia.*non-pixel)",
              "Material distribution expansion for Google's cloud-gaming platform."),
    StorySpec("holdout", "GOOG", "hold-goog-cloud-president", "WRITE",
              "Google Cloud president Tariq Shaukat leaves role",
              r"(google-cloud-president.*leaving|tariq-shaukat.*leaving)",
              "Senior leadership departure in a strategically important business."),
    StorySpec("holdout", "GOOG", "hold-goog-makani", "WRITE",
              "Alphabet shuts down Makani energy-kite unit",
              r"(alphabet.*shuts.*kite|makani.*energy|wind.*makani|takes-the-wind.*makani)",
              "Alphabet closes an Other Bets project and reallocates capital."),
    StorySpec("holdout", "WMT", "hold-wmt-q4-miss", "WRITE",
              "Walmart posts weak holiday/Q4 results and slower online-sales outlook",
              r"(walmart.*earnings|holiday.*sales.*walmart|walmart.*q4|walmart.*slowing-online|rare-miss-for-walmart|walmart.*disappoint|lackluster-holiday|slower-online-sales|q4-results-miss)",
              "Earnings miss and forward e-commerce growth concern."),
    StorySpec("holdout", "WMT", "hold-wmt-jetblack", "INVESTIGATE",
              "Walmart shuts Jetblack personal-shopping service",
              r"(walmart.*jetblack|jetblack.*walmart|shutters-jetblack|closes-jetblack)",
              "Closure of an experimental commerce service and strategic retrenchment."),
)


def _parse(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    return parsed.astimezone(timezone.utc)


def _load_bundle(split: str, ticker: str) -> tuple[Path, dict[str, object]]:
    path = REFERENCE_ROOT / split / f"{ticker}.json"
    return path, json.loads(path.read_text(encoding="utf-8"))


def _match_story(bundle: dict[str, object], spec: StorySpec) -> list[dict[str, object]]:
    replay_start = _parse(str(bundle["replay_start_utc"]))
    replay_end = _parse(str(bundle["replay_end_exclusive_utc"]))
    pattern = re.compile(spec.url_pattern, re.IGNORECASE)
    rows: list[dict[str, object]] = []
    for row in bundle["evidence"]:
        row = dict(row)
        observed = _parse(str(row["first_observed_at_utc"]))
        if not (replay_start <= observed < replay_end):
            continue
        if pattern.search(str(row.get("url", ""))):
            rows.append(row)
    return rows


def build_reference_labels() -> dict[str, object]:
    tickers = ("INTC","GILD","GOOG","BABA","BA","DIS","T","WMT","FDX","MU")
    splits = ("development","tuning","holdout")
    specs_by_unit: dict[tuple[str, str], list[StorySpec]] = {}
    for spec in STORIES:
        specs_by_unit.setdefault((spec.split, spec.ticker), []).append(spec)

    units: list[dict[str, object]] = []
    errors: list[str] = []
    for split in splits:
        for ticker in tickers:
            path, bundle = _load_bundle(split, ticker)
            stories: list[dict[str, object]] = []
            for spec in specs_by_unit.get((split, ticker), []):
                matches = _match_story(bundle, spec)
                if not matches:
                    errors.append(f"{spec.story_id}: no support matches")
                    continue
                times = [_parse(str(row["first_observed_at_utc"])) for row in matches]
                stories.append(
                    {
                        "reference_story_id": spec.story_id,
                        "label": spec.label,
                        "headline": spec.headline,
                        "earliest_investigable_tick_utc": min(times).isoformat(),
                        "last_support_tick_utc": max(times).isoformat(),
                        "supporting_source_record_ids": [
                            str(row["source_record_id"]) for row in matches
                        ],
                        "supporting_origin_count": len(
                            {
                                str(row.get("origin_id", ""))
                                for row in matches
                                if row.get("origin_id")
                            }
                        ),
                        "rationale": spec.rationale,
                    }
                )
            units.append(
                {
                    "split": split,
                    "ticker": ticker,
                    "reference_bundle_path": str(path.relative_to(repo_root())),
                    "reference_bundle_sha256": sha256_file(path),
                    "story_count": len(stories),
                    "stories": stories,
                }
            )

    if errors:
        raise ValueError("; ".join(errors))
    payload: dict[str, object] = {
        "schema_version": 1,
        "kind": "historical_core_v3_1_blind_reference_labels",
        "labeling_method": "blind editorial review of frozen GDELT reference bundles before detector outputs",
        "detector_outputs_inspected": False,
        "sec_anchors_inspected": False,
        "market_outcomes_inspected": False,
        "units": units,
    }
    write_json_atomic(OUTPUT_PATH, payload)
    return payload


def validate_reference_labels(payload: dict[str, object]) -> dict[str, object]:
    errors: list[str] = []
    units = list(payload.get("units", []))
    if len(units) != 30:
        errors.append("expected exactly 30 reference units")
    seen = set()
    by_split: dict[str, dict[str, int]] = {}
    for raw in units:
        unit = dict(raw)
        key = (str(unit["split"]), str(unit["ticker"]))
        if key in seen:
            errors.append(f"duplicate unit {key}")
        seen.add(key)
        stories = list(unit.get("stories", []))
        if int(unit.get("story_count", -1)) != len(stories):
            errors.append(f"story count mismatch {key}")
        issuers_with_story = bool(stories)
        split_stats = by_split.setdefault(
            str(unit["split"]),
            {"stories": 0, "issuers": 0},
        )
        split_stats["stories"] += len(stories)
        split_stats["issuers"] += int(issuers_with_story)
        for story in stories:
            story = dict(story)
            if story.get("label") not in {"INVESTIGATE", "WRITE"}:
                errors.append(f"invalid label {story.get('reference_story_id')}")
            if not story.get("supporting_source_record_ids"):
                errors.append(f"story has no support {story.get('reference_story_id')}")
            if _parse(str(story["earliest_investigable_tick_utc"])) > _parse(
                str(story["last_support_tick_utc"])
            ):
                errors.append(f"invalid chronology {story.get('reference_story_id')}")
    if payload.get("detector_outputs_inspected") is not False:
        errors.append("detector leakage flag")
    if payload.get("sec_anchors_inspected") is not False:
        errors.append("SEC leakage flag")
    if payload.get("market_outcomes_inspected") is not False:
        errors.append("market leakage flag")
    holdout = by_split.get("holdout", {"stories": 0, "issuers": 0})
    holdout_sufficient = holdout["stories"] >= 6 and holdout["issuers"] >= 3
    return {
        "valid": not errors and holdout_sufficient,
        "errors": errors,
        "units": len(units),
        "by_split": by_split,
        "holdout_sufficient": holdout_sufficient,
    }


if __name__ == "__main__":
    payload = build_reference_labels()
    print(json.dumps(validate_reference_labels(payload), indent=2, sort_keys=True))
