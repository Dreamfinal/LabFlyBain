# 2026-10-01 - S10 free-source follow-up documentation screen 03

## Intent

Continue the exact next action under D-024 without changing D-021. Screen additional genuinely new public/open corpus and event-index paths at documentation/terms level only.

## Evidence boundary

- Documentation only; no candidate records acquired.
- No issuer coverage inspected.
- No paid access, trials, credits, or evaluation access used.
- D-016 thresholds and D-017 aliases/mappings unchanged.
- No 2021-2023 selection evidence, target/model outcomes, protocol v1.1, S20, benchmark, training, tuning, Recall, NTAR, latency, cost, or quality work.

Machine-readable result:
- `experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate-v2-followup-03.json`

## Europe Media Monitor (EMM)

Result: **reject before data access**.

EMM is a strong structural candidate: the EU/JRC system monitors thousands of news sources, updates frequently, and a published EMM metadata format describes rich source/document metadata. The relevant EU metadata dataset is licensed CC BY 4.0.

However, the EMM copyright notice explicitly warns that permission for use of article titles may need to be obtained from the respective newspaper publishers. D-021 requires commercial retention/use of title/headline metadata, so this is a fail-closed commercial-rights problem.

The open artifact reviewed is also a specific 2020 MediSys/COVID-19 dataset. The reviewed public documentation does not establish a general reproducibly downloadable $0 EMM archive spanning the complete frozen 2018-2020 calendar.

Documentation:
- https://data.europa.eu/en/publications/use-cases/europe-media-monitor-newsbrief
- https://knowledge4policy.ec.europa.eu/online-resource/europe-media-monitor-emm_en
- https://jeodpp.jrc.ec.europa.eu/ftp/public/JRC-OpenData/LANGUAGE-TECHNOLOGY/EMM_collection/2020_MediSys_Covid19_dataset/EMM.data-format.V1.0.07.pdf

## WCEP multi-document summarization dataset

Result: **reject before data access**.

WCEP pairs Wikipedia Current Events summaries with external publisher articles. Its reproduction pipeline retrieves cited articles from the Internet Archive Wayback Machine and expands clusters using Common Crawl News.

That makes WCEP reproducible as a research pipeline, but does not grant commercial rights to the third-party publisher articles/headlines. Common Crawl third-party commercial rights are already a D-022 fail-closed boundary. The event date is also not a documented per-article publication or first-observed availability clock, and archive retrieval does not establish one.

Documentation:
- https://aclanthology.org/2020.acl-main.120/
- https://github.com/complementizer/wcep-mds-dataset

## EventKG

Result: **reject before data access**.

EventKG is open and CC BY 4.0 with provenance across Wikidata, DBpedia, YAGO, Wikipedia event lists, and Wikipedia Current Events.

Its temporal semantics describe real-world event/existence times, such as event start/end timestamps. Those are not article publication or first-observed news-availability timestamps. EventKG is therefore an event knowledge graph, not the required causal news-item stream with independently timestamped publisher items.

Documentation:
- https://eventkg.l3s.uni-hannover.de/
- https://eventkg.l3s.uni-hannover.de/schema_model.html
- https://arxiv.org/abs/1905.08794

## NOW Corpus (News on the Web)

Result: **reject before data access**.

NOW has excellent breadth: many publishers, countries, and history from 2010 onward. But the complete downloadable corpus is explicitly sold as a one-time purchase/subscription product. Public samples are not the required reproducible 2018-2020 evidence, and the corpus consists of copyrighted third-party publisher material without an explicit commercial automated-use grant matching D-021.

Documentation:
- https://www.corpusdata.org/now_corpus.asp
- https://www.corpusdata.org/formats.asp
- https://www.english-corpora.org/now/

## Result

Four new paths were screened. None is authorized for a D-016-calendar schema/provenance probe.

The same-contract search space is now increasingly concentrated around a rare combination:
- multi-publisher scale;
- $0 reproducible 2018-2020 history;
- explicit commercial rights over the metadata actually needed by LAB-001;
- time-of-day publication or first-observed semantics;
- original publisher identity;
- scalable issuer association.

D-022 through D-024 and this checkpoint have not found a source satisfying all of them.

## Durable decision

Record D-025:
- keep D-021 unchanged;
- EMM, WCEP, EventKG, and NOW do not advance;
- no source records, schema probe, or coverage inspection is authorized;
- remain in S10 / `redesign_required`.

## Tests and checks

- Added `tests/test_source_documentation_gate_v2_followup_03.py` with 3 integrity tests.
- Targeted D-025 tests: 3 passed, 0 failed.
- Full unittest suite: 70 passed, 0 failed.
- `git diff --check`: passes.
- No candidate records or issuer coverage were acquired or inspected.

## Exact next action

Remain in S10.

Continue documentation discovery only for genuinely new paths absent from D-022 through D-025. The remaining high-value direction is an explicitly open/commercial **multi-publisher metadata index** or a predeclared federation of original publishers whose archives expose exact publication/observation times and commercial-reusable metadata at $0.

Do not revisit rejected candidates or ordinary paid-history APIs without new documentation that changes a previously unresolved hard gate.
