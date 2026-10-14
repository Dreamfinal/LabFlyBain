from pathlib import Path
import json, subprocess

ROOT = Path(__file__).resolve().parents[4]
PINS = ROOT / "experiments/LAB-002-social-news-radar/manifests/s20-implementation/implementation-pins.json"

def clean_blob_id(rel: str, data: bytes) -> str:
    return subprocess.run(
        ["git", "hash-object", f"--path={rel}", "--stdin"],
        cwd=ROOT, input=data, check=True, stdout=subprocess.PIPE,
    ).stdout.decode("ascii").strip()

def text_attr(rel: str) -> str:
    out = subprocess.check_output(["git", "check-attr", "text", "--", rel], cwd=ROOT, text=True)
    return out.rstrip().rsplit(": ", 1)[-1]

pins = json.loads(PINS.read_text(encoding="utf-8"))
rows = []
for item in pins["files"]:
    rel = item["path"]
    pinned = item["git_blob_sha1"]
    blob = subprocess.check_output(["git", "cat-file", "blob", f"HEAD:{rel}"], cwd=ROOT)
    work = (ROOT / rel).read_bytes()
    attr = text_attr(rel)
    actual_id = clean_blob_id(rel, work)
    row = {
        "path": rel, "text_attr": attr, "pinned_git_blob_sha1": pinned,
        "actual_worktree_clean_blob_sha1": actual_id,
        "actual_worktree_pass": actual_id == pinned,
    }
    if attr != "unset":
        lf = blob.replace(b"\r\n", b"\n")
        crlf = lf.replace(b"\n", b"\r\n")
        lf_id = clean_blob_id(rel, lf)
        crlf_id = clean_blob_id(rel, crlf)
        row.update({
            "lf_clean_blob_sha1": lf_id,
            "crlf_clean_blob_sha1": crlf_id,
            "lf_pass": lf_id == pinned,
            "crlf_pass": crlf_id == pinned,
            "eol_equivalence_required": True,
        })
    else:
        row.update({
            "eol_equivalence_required": False,
            "exact_blob_clean_hash_pass": clean_blob_id(rel, blob) == pinned,
        })
    rows.append(row)

result = {
    "schema_version": 1, "decision_id": "D-140",
    "files_checked": len(rows),
    "actual_worktree_all_pass": all(r["actual_worktree_pass"] for r in rows),
    "text_eol_variants_all_pass": all(
        (not r["eol_equivalence_required"]) or (r["lf_pass"] and r["crlf_pass"])
        for r in rows
    ),
    "rows": rows,
}
result["verdict"] = "PASS" if result["actual_worktree_all_pass"] and result["text_eol_variants_all_pass"] else "FAIL"
print(json.dumps(result, indent=2, sort_keys=True))
