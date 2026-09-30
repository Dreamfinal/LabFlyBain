from __future__ import annotations

import csv
import os
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

from .common import sha256_file, write_json_atomic


DEFAULT_UA = "LabFlyBain/0.1 (+https://github.com/Dreamfinal/LabFlyBain)"


@dataclass(frozen=True)
class SourceArtifact:
    url: str
    local_path: str
    byte_size: int
    sha256: str
    expected_sha256: str | None
    verified: bool
    response_etag: str | None = None


def _open_with_retries(
    request: urllib.request.Request, timeout: int, retries: int = 5
):
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            return urllib.request.urlopen(request, timeout=timeout)
        except urllib.error.HTTPError as exc:
            last_error = exc
            if exc.code == 416:
                raise
            if exc.code not in {429, 500, 502, 503, 504} or attempt + 1 == retries:
                raise
            time.sleep(min(2**attempt, 16))
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            last_error = exc
            if attempt + 1 == retries:
                raise
            time.sleep(min(2**attempt, 16))
    raise RuntimeError(f"unreachable retry state: {last_error}")


def _artifact_from_existing(
    url: str, destination: Path, expected_sha256: str | None
) -> SourceArtifact:
    digest = sha256_file(destination)
    verified = expected_sha256 is None or digest.lower() == expected_sha256.lower()
    if not verified:
        raise ValueError(
            f"artifact hash mismatch for {destination}: {digest} != {expected_sha256}"
        )
    return SourceArtifact(
        url=url,
        local_path=str(destination),
        byte_size=destination.stat().st_size,
        sha256=digest,
        expected_sha256=expected_sha256,
        verified=True,
    )


def download_resumable(
    url: str,
    destination: Path,
    *,
    expected_sha256: str | None = None,
    user_agent: str = DEFAULT_UA,
    timeout: int = 120,
    chunk_size: int = 8 * 1024 * 1024,
) -> SourceArtifact:
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_suffix(destination.suffix + ".part")

    if destination.exists():
        return _artifact_from_existing(url, destination, expected_sha256)

    offset = partial.stat().st_size if partial.exists() else 0
    headers = {"User-Agent": user_agent, "Accept-Encoding": "identity"}
    if offset:
        headers["Range"] = f"bytes={offset}-"
    request = urllib.request.Request(url, headers=headers)

    try:
        response = _open_with_retries(request, timeout=timeout)
    except urllib.error.HTTPError as exc:
        if exc.code == 416 and partial.exists():
            digest = sha256_file(partial, chunk_size=chunk_size)
            if expected_sha256 is not None and digest.lower() == expected_sha256.lower():
                os.replace(partial, destination)
                return _artifact_from_existing(url, destination, expected_sha256)
        raise

    status = getattr(response, "status", response.getcode())
    if offset and status != 206:
        response.close()
        partial.unlink(missing_ok=True)
        offset = 0
        request = urllib.request.Request(
            url,
            headers={"User-Agent": user_agent, "Accept-Encoding": "identity"},
        )
        response = _open_with_retries(request, timeout=timeout)

    mode = "ab" if offset else "wb"
    etag = response.headers.get("ETag")
    with response, partial.open(mode) as output:
        while chunk := response.read(chunk_size):
            output.write(chunk)
        output.flush()
        os.fsync(output.fileno())

    os.replace(partial, destination)
    digest = sha256_file(destination, chunk_size=chunk_size)
    verified = expected_sha256 is None or digest.lower() == expected_sha256.lower()
    if not verified:
        raise ValueError(
            f"downloaded artifact hash mismatch for {destination}: "
            f"{digest} != {expected_sha256}"
        )
    return SourceArtifact(
        url=url,
        local_path=str(destination),
        byte_size=destination.stat().st_size,
        sha256=digest,
        expected_sha256=expected_sha256,
        verified=verified,
        response_etag=etag,
    )


def inspect_csv_header(path: Path, required_columns: Iterable[str]) -> list[str]:
    with path.open(
        "r", encoding="utf-8-sig", newline="", errors="replace"
    ) as handle:
        reader = csv.reader(handle)
        header = next(reader)
    missing = [column for column in required_columns if column not in header]
    if missing:
        raise ValueError(f"missing required FNSPID columns: {missing}; header={header}")
    return header


def write_source_manifest(
    path: Path,
    artifacts: list[SourceArtifact],
    *,
    base_dir: Path | None = None,
    metadata: dict[str, object] | None = None,
) -> None:
    records = []
    for artifact in artifacts:
        record = asdict(artifact)
        if base_dir is not None:
            local = Path(record["local_path"]).resolve()
            try:
                record["local_path"] = str(local.relative_to(base_dir.resolve()))
            except ValueError:
                pass
        records.append(record)
    payload: dict[str, object] = {"schema_version": 1, "artifacts": records}
    if metadata:
        payload["source_identity"] = metadata
    write_json_atomic(path, payload)
