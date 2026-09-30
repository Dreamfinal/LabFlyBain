# Data Area

Raw and generated large datasets are local-only by default.

Structure:
- `data/raw/` — immutable acquired source artifacts (gitignored), including FNSPID and SEC files;
- `data/cache/` — temporary acquisition/schema probes (gitignored);
- `data/interim/` — normalized local stores such as the FNSPID metadata SQLite database (gitignored);
- `data/processed/` — generated feature-stream partitions (gitignored);
- experiment manifests/hashes live under `experiments/LAB-001-market-loom/manifests/` and are commit candidates.

The frozen source for LAB-001 is FNSPID `Stock_news/nasdaq_exteral_data.csv` at Hugging Face commit `fcd1056`, verified against the SHA-256 in `PROTOCOL.md`.

Raw article bodies are never detector inputs and are not copied into the normalized SQLite store.
