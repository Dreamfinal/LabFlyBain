from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from lab002_s60_shared import SharedRunnerPool, load_dev_tapes
from lab002_s70_locked import run_locked_episode

code = json.loads((ROOT / "experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json").read_bytes())
fly = json.loads((ROOT / "experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline/fly32-dev-result.json").read_bytes())
tapes = load_dev_tapes(ROOT)
indices = [0, 1, 223, 447]
rows = []
errors = []
with SharedRunnerPool() as runner:
    isolation = runner.isolation_summary
    for ordinal in indices:
        item = tapes[ordinal]
        code_lane = ordinal & 1
        fly_lane = 1 - code_lane
        row = run_locked_episode(
            runner, item.tape, code_lane=code_lane, fly_lane=fly_lane
        )
        expected_code = code["configurations"][9]["episode_action_sha256"][ordinal]
        expected_fly = fly["configurations"][1]["episode_action_sha256"][ordinal]
        if row["code"]["action_sha256"] != expected_code:
            errors.append(f"CODE_ACTION_{ordinal}")
        if row["fly"]["action_sha256"] != expected_fly:
            errors.append(f"FLY_ACTION_{ordinal}")
        if len(bytes.fromhex(row["code"]["actions_hex"])) != 256:
            errors.append(f"CODE_ACTION_BYTES_{ordinal}")
        if len(bytes.fromhex(row["fly"]["actions_hex"])) != 256:
            errors.append(f"FLY_ACTION_BYTES_{ordinal}")
        rows.append({
            "ordinal": ordinal,
            "tape_sha256": row["tape_sha256"],
            "code_lane": code_lane,
            "fly_lane": fly_lane,
            "code_action_sha256": row["code"]["action_sha256"],
            "fly_action_sha256": row["fly"]["action_sha256"],
            "code_cpu": row["code"]["resource"]["process_cpu_seconds"],
            "fly_cpu": row["fly"]["resource"]["process_cpu_seconds"],
            "code_rss": row["code"]["resource"]["peak_rss_bytes"],
            "fly_rss": row["fly"]["resource"]["peak_rss_bytes"],
        })
out = {
    "schema_version":1,
    "decision_id":"D-163",
    "dev_only":True,
    "locked_data_used":False,
    "indices":indices,
    "rows":rows,
    "isolation":isolation,
    "errors":errors,
    "verdict":"PASS" if not errors else "FAIL",
}
print(json.dumps(out,indent=2,sort_keys=True))
