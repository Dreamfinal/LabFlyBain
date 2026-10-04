"""Byte verification only; never deserialize evaluation labels into semantics."""
import hashlib
import json
from pathlib import Path
import sys

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def verify_bundle(root, artifact_base, manifest_path, manifest_sha):
    manifest=Path(manifest_path)
    if sha(manifest)!=manifest_sha: raise ValueError("scope_bundle_manifest_drift")
    bundle=json.loads(manifest.read_text(encoding="utf-8"))
    for name,digest in bundle["source_config_sha256"].items():
        path=(Path(root)/name).resolve()
        if not path.is_relative_to(Path(root).resolve()) or sha(path)!=digest:
            raise ValueError("scope_bundle_source_config_drift")
    for name,digest in bundle["evidence_sha256"].items():
        path=(Path(artifact_base)/name).resolve()
        if not path.is_relative_to(Path(artifact_base).resolve()) or sha(path)!=digest:
            raise ValueError("scope_bundle_evidence_drift")
    interpreter=bundle["python"]
    if sha(interpreter["executable"])!=interpreter.get("sha256",interpreter.get("executable_sha256")):
        raise ValueError("scope_bundle_interpreter_drift")
    if sys.version!=interpreter["version"]: raise ValueError("scope_bundle_interpreter_version")
    for item in interpreter.get("stdlib_used",{}).values():
        if sha(item["path"])!=item["sha256"]: raise ValueError("scope_bundle_stdlib_drift")
    assessment=bundle.get("scope",bundle)
    if assessment.get("status")!="SUPPORTED" or any(assessment.get(k)!="PASS" for k in ["A","B","C","D"]):
        raise ValueError("scope_bundle_not_qualified")
    return bundle
