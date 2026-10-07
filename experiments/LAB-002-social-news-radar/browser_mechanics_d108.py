"""D108 development-only HTTP browser body. No controller, labels or LLM.

Raw responses, observations and local route packets MUST stay outside Git.
Replay reconstructs observations from saved response bytes and action receipts;
it never uses the network or hydrates old observations from current objects.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import jsonschema

VERSION = "d108-http-v0.1"
HOST = "https://public.api.bsky.app/xrpc/"
SELECTED_ACTOR = "did:plc:jbvnehrrdqoulco4rf5gxg5r"
SELECTED_HANDLE = "reuters.com"
LIMITS = dict(visible_presentations=50, actions=12, opens=2, expansions=1,
              depth=2, routes=2, requests=6, response_bytes=1048576,
              total_response_bytes=5242880, wall_seconds=120,
              cpu_seconds=10, ram_bytes=134217728)
ACTION_KINDS = ("NEXT_FEED", "OPEN_ITEM", "EXPAND_THREAD", "BACK", "SKIP", "ROUTE")


def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write(path, value):
    with path.open("xb") as f:
        f.write(canonical(value))
        f.flush()
        os.fsync(f.fileno())


def clock():
    return dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                monotonic_ns=time.monotonic_ns())


def memory():
    # Windows process working-set/peak; not full-host or browser RSS.
    if sys.platform != "win32":
        return None
    import ctypes as c
    from ctypes import wintypes as w

    class PMC(c.Structure):
        _fields_ = [("cb", w.DWORD), ("PageFaultCount", w.DWORD)] + [
            (name, c.c_size_t) for name in ("PeakWorkingSetSize", "WorkingSetSize",
            "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage",
            "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage",
            "PagefileUsage", "PeakPagefileUsage")]
    p = PMC()
    p.cb = c.sizeof(p)
    kernel = c.WinDLL("kernel32", use_last_error=True)
    kernel.GetCurrentProcess.restype = w.HANDLE
    psapi = c.WinDLL("psapi", use_last_error=True)
    psapi.GetProcessMemoryInfo.argtypes = [w.HANDLE, c.POINTER(PMC), w.DWORD]
    if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(), c.byref(p), p.cb):
        raise OSError(c.get_last_error())
    return dict(working_set_bytes=p.WorkingSetSize, peak_working_set_bytes=p.PeakWorkingSetSize)


def bounded(s, n):
    if not isinstance(s, str):
        raise ValueError("expected text")
    return unicodedata.normalize("NFC", s)[:n]


def observation_validator():
    schema = json.loads(Path(__file__).with_name("browser-observation-d108.schema.json").read_bytes())
    return jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker())


def validate_observation(validator, observation):
    errors = list(validator.iter_errors(observation))
    if errors:
        # ValidationError.__str__ would disclose social content in tool output.
        path = "/".join(str(p) for p in errors[0].absolute_path)
        raise ValueError("observation schema violation: " + path + " / " + errors[0].validator)


def native_id(uri):
    if not isinstance(uri, str) or not re.fullmatch(
            r"at://did:(?:plc:[a-z2-7]+|web:[^/]+)/app\.bsky\.feed\.post/[A-Za-z0-9._~:-]+", uri):
        raise ValueError("invalid native post ID")
    return uri


class Body:
    def __init__(self, actor):
        self.actor = actor
        self.view = "FEED"
        self.items = []
        self.cursor = None
        self.stack = []
        self.first = {}
        self.used = dict(visible_presentations=0, actions=0, opens=0, expansions=0, routes=0)

    def spec(self, action):
        kind = action["kind"]
        item = action.get("item_id")
        if kind != "START":
            if kind not in ACTION_KINDS or self.used["actions"] >= LIMITS["actions"]:
                raise ValueError("invalid action or action budget")
            needs_item = kind in ("OPEN_ITEM", "EXPAND_THREAD", "SKIP", "ROUTE")
            if set(action) != ({"kind", "item_id"} if needs_item else {"kind"}):
                raise ValueError("invalid action fields")
            if needs_item and item not in [p["item_id"] for p in self.items]:
                raise ValueError("item is not currently observed")
        elif set(action) != {"kind"} or self.items or self.first or self.used["actions"]:
            raise ValueError("START may only initialize with exact fields")
        if kind in ("START", "NEXT_FEED"):
            if self.view != "FEED" or (kind == "NEXT_FEED" and not self.cursor):
                raise ValueError("feed/cursor unavailable")
            # Refuse network work that could exceed presentation budget.
            if self.used["visible_presentations"] + 10 > LIMITS["visible_presentations"]:
                raise ValueError("visible budget")
            params = dict(actor=self.actor, limit=10, filter="posts_with_replies", includePins="false")
            if kind == "NEXT_FEED":
                params["cursor"] = self.cursor
            return "app.bsky.feed.getAuthorFeed", params
        if kind in ("OPEN_ITEM", "EXPAND_THREAD"):
            dim = "opens" if kind == "OPEN_ITEM" else "expansions"
            max_items = 1 if kind == "OPEN_ITEM" else 10
            if (self.used[dim] >= LIMITS[dim] or len(self.stack) >= LIMITS["depth"]
                    or self.used["visible_presentations"] + max_items > LIMITS["visible_presentations"]):
                raise ValueError("navigation budget")
            if kind == "OPEN_ITEM" and self.view != "FEED":
                raise ValueError("OPEN requires feed")
            if kind == "EXPAND_THREAD" and self.view != "ITEM":
                raise ValueError("EXPAND requires item")
            return (("app.bsky.feed.getPosts", {"uris": item}) if kind == "OPEN_ITEM"
                    else ("app.bsky.feed.getPostThread", dict(uri=item, depth=1, parentHeight=0)))
        if kind == "BACK" and not self.stack:
            raise ValueError("no previous view")
        if kind == "ROUTE" and self.used["routes"] >= LIMITS["routes"]:
            raise ValueError("route budget")
        return None

    def item(self, post, received, seq):
        uri = native_id(post["uri"])
        rec = post["record"]
        text = bounded(rec["text"], 4096)
        first = self.first.setdefault(uri, dict(received, observation_seq=seq))
        facets = rec.get("facets", [])
        urls = []
        for facet in facets:
            for feat in facet.get("features", []):
                if feat.get("$type") == "app.bsky.richtext.facet#link":
                    urls.append(bounded(feat["uri"], 2048))
        urls += re.findall(r"https?://[^\s<>]+", text)
        reply = rec.get("reply", {})
        embed = rec.get("embed", {})
        if embed.get("$type") == "app.bsky.embed.recordWithMedia":
            embed = embed.get("record", {})
        quoted = embed.get("record", {}).get("uri") if embed.get("$type") == "app.bsky.embed.record" else None
        if rec.get("embed", {}).get("$type") == "app.bsky.embed.external":
            urls.append(bounded(rec["embed"]["external"]["uri"], 2048))
        rkey = uri.rsplit("/", 1)[1]
        author = post["author"]
        return dict(item_id=uri, revision_cid=bounded(post["cid"], 128),
                    text=text, text_truncated=len(rec["text"]) > 4096,
                    author=dict(did=bounded(author["did"], 256), handle=bounded(author["handle"], 256)),
                    source_time=bounded(rec["createdAt"], 64),
                    appview_indexed_time=post.get("indexedAt"),
                    first_observed=copy.deepcopy(first), evidence_received=copy.deepcopy(received),
                    engagement={k: post.get(k) for k in ("likeCount", "replyCount", "repostCount", "quoteCount")},
                    urls=list(dict.fromkeys(urls))[:16],
                    hashtags=re.findall(r"(?<!\w)#(\w+)", text)[:16],
                    cashtags=re.findall(r"(?<!\w)\$([A-Za-z][A-Za-z0-9]{0,14})", text)[:16],
                    numbers=re.findall(r"[+-]?\d+(?:[.,]\d+)*%?", text)[:32],
                    relations=dict(root=reply.get("root", {}).get("uri"),
                                   parent=reply.get("parent", {}).get("uri"), quote=quoted),
                    browser_url=f"https://bsky.app/profile/{author['did']}/post/{rkey}")

    def apply(self, action, data, received, seq):
        self.spec(action)
        kind = action["kind"]
        coverage = dict(state="BOUNDED_SNAPSHOT", complete=False, loading=False,
                        error=None, gaps="UNOBSERVED_BETWEEN_REQUESTS", omitted=0)
        if kind != "START":
            self.used["actions"] += 1
        if kind in ("START", "NEXT_FEED", "OPEN_ITEM", "EXPAND_THREAD"):
            if kind in ("OPEN_ITEM", "EXPAND_THREAD"):
                self.stack.append((self.view, copy.deepcopy(self.items), self.cursor))
                self.used["opens" if kind == "OPEN_ITEM" else "expansions"] += 1
            if kind in ("START", "NEXT_FEED"):
                feed = data["feed"]
                posts = [p["post"] for p in feed]
                self.cursor = data.get("cursor")
                self.view = "FEED"
            elif kind == "OPEN_ITEM":
                posts = data["posts"]
                if len(posts) != 1 or posts[0]["uri"] != action["item_id"]:
                    raise ValueError("open target missing/mismatched")
                self.view = "ITEM"
            else:
                thread = data["thread"]
                if thread.get("$type") != "app.bsky.feed.defs#threadViewPost" or thread["post"]["uri"] != action["item_id"]:
                    raise ValueError("thread target unavailable/mismatched")
                replies = thread.get("replies", [])
                posts = [thread["post"]] + [r["post"] for r in replies if "post" in r]
                coverage["omitted"] = max(0, len(posts)-10) + sum("post" not in r for r in replies)
                self.view = "THREAD"
            if len(posts) > 10 and kind != "EXPAND_THREAD":
                raise ValueError("feed exceeds requested bound")
            self.items = [self.item(p, received, seq) for p in posts[:10]]
            self.used["visible_presentations"] += len(self.items)
        elif kind == "BACK":
            self.view, self.items, self.cursor = self.stack.pop()
            coverage["state"] = "RESTORED_SNAPSHOT"
        elif kind == "ROUTE":
            self.used["routes"] += 1
        return dict(schema_version=VERSION, observation_seq=seq, platform="bluesky",
                    view_type=self.view, actor=self.actor, step_clock=received,
                    items=copy.deepcopy(self.items),
                    navigation=dict(depth=len(self.stack), cursor=self.cursor,
                                    last_action=copy.deepcopy(action)), coverage=coverage,
                    budget_remaining={k: LIMITS[k]-v for k, v in self.used.items()})


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def request(spec, out, number, start, cpu_start):
    method, params = spec
    url = HOST + method + "?" + urllib.parse.urlencode(params)
    remaining = LIMITS["wall_seconds"] - (time.perf_counter() - start)
    if remaining <= 0 or time.process_time()-cpu_start > LIMITS["cpu_seconds"]:
        raise ValueError("time budget")
    before = clock()
    status, headers, error, raw = None, {}, None, b""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "LabFlyBain-D108-mechanics/0.1",
                                                   "Accept": "application/json", "Accept-Encoding": "identity"})
        try:
            response = urllib.request.build_opener(NoRedirect).open(req, timeout=min(15, remaining))
        except urllib.error.HTTPError as exc:
            response = exc
        with response:
            status = response.status
            headers = {k.lower(): v for k, v in response.headers.items()
                       if k.lower() in ("date", "content-type", "content-length", "cache-control", "age", "etag", "retry-after")
                       or k.lower().startswith("ratelimit")}
            raw = response.read(LIMITS["response_bytes"] + 1)
    except Exception as exc:
        error = type(exc).__name__
    received = clock()  # full response received; never use source time as local availability
    name = f"response-{number:02d}.json"
    with (out / name).open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    receipt = dict(url=url, request_started=before, received=received, status=status,
                   headers=headers, error=error, bytes=len(raw), sha256=sha(raw),
                   body_file=name, retries=0, auth_supplied=False,
                   truncated=len(raw) > LIMITS["response_bytes"])
    write(out / f"request-{number:02d}.json", receipt)
    if status != 200 or error or receipt["truncated"]:
        raise ValueError("request rejected/failed/oversize; retained receipt; no retry")
    return json.loads(raw), receipt


def run(out, actor):
    if actor != SELECTED_ACTOR:
        raise ValueError("capture actor must match preverified Reuters DID")
    repo = Path(__file__).resolve().parents[2]
    if out.resolve().is_relative_to(repo):
        raise ValueError("raw evidence must be outside repository")
    out.mkdir(parents=True, exist_ok=False)
    write(out / "declaration.json", dict(schema_version=VERSION, actor=actor,
        actor_handle=SELECTED_HANDLE, limits=LIMITS,
        declared=clock(), mode="DEVELOPMENT_MECHANICS_ONLY", source=HOST,
        script_sha256=sha(Path(__file__).read_bytes()),
        observation_schema_sha256=sha(Path(__file__).with_name("browser-observation-d108.schema.json").read_bytes()),
        action_schema_sha256=sha(Path(__file__).with_name("browser-action-d108.schema.json").read_bytes()),
        script=["START", "SKIP(first)", "OPEN_ITEM(first)", "EXPAND_THREAD(first)",
                "BACK", "BACK", "NEXT_FEED", "ROUTE(first of next feed)"]))
    start, cpu_start = time.perf_counter(), time.process_time()
    validator = observation_validator()
    body, requests, byte_count, prev, rows = Body(actor), 0, 0, "0"*64, 0
    actions = [{"kind": "START"}, {"kind": "SKIP"}, {"kind": "OPEN_ITEM"},
               {"kind": "EXPAND_THREAD"}, {"kind": "BACK"}, {"kind": "BACK"},
               {"kind": "NEXT_FEED"}, {"kind": "ROUTE"}]
    error, events = None, 0
    try:
        with (out / "tape.jsonl").open("xb") as tape:
            for seq, action in enumerate(actions):
                spec = None
                if action["kind"] in ("SKIP", "OPEN_ITEM", "EXPAND_THREAD", "ROUTE"):
                    if not body.items:
                        raise ValueError("empty view; stop, no source replacement")
                    action["item_id"] = body.items[0]["item_id"]
                spec = body.spec(action)
                if time.perf_counter()-start >= LIMITS["wall_seconds"] or time.process_time()-cpu_start > LIMITS["cpu_seconds"]:
                    raise ValueError("time budget")
                ram = memory()
                if ram and ram["peak_working_set_bytes"] > LIMITS["ram_bytes"]:
                    raise ValueError("RAM budget")
                data, receipt, received = None, None, clock()
                if spec:
                    if requests >= LIMITS["requests"] or byte_count + LIMITS["response_bytes"]+1 > LIMITS["total_response_bytes"]:
                        raise ValueError("request/byte budget")
                    requests += 1
                    data, receipt = request(spec, out, requests, start, cpu_start)
                    received = receipt["received"]
                    byte_count += receipt["bytes"]
                obs = body.apply(action, data, received, seq)
                validate_observation(validator, obs)
                event = dict(action=action, receipt=receipt, observation=obs, previous_sha256=prev)
                digest = sha(canonical(event))
                event["sha256"] = digest
                tape.write(canonical(event))
                tape.flush()
                os.fsync(tape.fileno())
                prev, rows, events = digest, rows+1, events+1
                if action["kind"] == "ROUTE":
                    write(out / f"route-{seq:02d}.json", dict(mode="MECHANICAL_QUEUE_ONLY_NO_LLM", item=body.items[0]))
                # Record completed step before stopping; no successful seal if
                # a blocking read or final action exceeded the resource envelope.
                ram = memory()
                if (time.perf_counter()-start > LIMITS["wall_seconds"]
                        or time.process_time()-cpu_start > LIMITS["cpu_seconds"]
                        or (ram and ram["peak_working_set_bytes"] > LIMITS["ram_bytes"])):
                    raise ValueError("post-step resource budget")
    except Exception as exc:
        error = type(exc).__name__ + ": " + str(exc)
        # Seal the failed action boundary as the terminal tape event as well as
        # retaining its raw response. No failed attempt disappears from replay.
        failed_receipt_path = out / f"request-{requests:02d}.json"
        failed_receipt = (json.loads(failed_receipt_path.read_bytes())
                          if spec and failed_receipt_path.exists() else None)
        terminal = dict(event_type="ERROR", attempted_action=action,
                        attempted_observation_seq=seq, error=error,
                        receipt=failed_receipt, clock=clock(),
                        previous_sha256=prev)
        digest = sha(canonical(terminal))
        terminal["sha256"] = digest
        with (out / "tape.jsonl").open("ab") as tape:
            tape.write(canonical(terminal))
            tape.flush()
            os.fsync(tape.fileno())
        prev, events = digest, events+1
    retained_receipts = [json.loads(p.read_bytes()) for p in sorted(out.glob("request-*.json"))]
    summary = dict(status="PASS" if error is None else "STOPPED", error=error,
                   wall_seconds=time.perf_counter()-start, process_cpu_seconds=time.process_time()-cpu_start,
                   memory=memory(), requests=requests,
                   response_bytes=sum(r["bytes"] for r in retained_receipts), observations=rows,
                   events=events,
                   http_errors=sum(r["status"] != 200 for r in retained_receipts),
                   transport_errors=sum(r["error"] is not None for r in retained_receipts),
                   parse_errors=int(bool(error and error.startswith("JSONDecodeError:"))),
                   coverage="BOUNDED_SNAPSHOTS_INTER_REQUEST_GAPS_UNKNOWN",
                   used=body.used, distinct_items=len(body.first), final_chain_sha256=prev,
                   tape_bytes=(out/"tape.jsonl").stat().st_size, retries=0,
                   clock_resolution=time.get_clock_info("process_time").resolution,
                   no_llm=True, no_controller=True, no_labels=True,
                   measurement_scope="capture loop including schema construction, HTTP/extraction/fsync; excludes interpreter/import/declaration startup; RAM peak is whole process",
                   jsonschema_version=importlib.metadata.version("jsonschema"),
                   unicode_version=unicodedata.unidata_version,
                   python=sys.version, executable=sys.executable, platform=sys.platform)
    write(out / "summary.json", summary)
    return summary


def replay(out):
    declaration = json.loads((out/"declaration.json").read_bytes())
    if declaration["schema_version"] != VERSION or declaration["limits"] != LIMITS:
        raise ValueError("version/limit mismatch")
    if declaration.get("script_sha256") and declaration["script_sha256"] != sha(Path(__file__).read_bytes()):
        raise ValueError("script pin mismatch")
    action_pin = declaration.get("action_schema_sha256")
    if action_pin and action_pin != sha(Path(__file__).with_name("browser-action-d108.schema.json").read_bytes()):
        raise ValueError("action schema pin mismatch")
    if "actor_handle" in declaration and (declaration["actor"] != SELECTED_ACTOR
            or declaration["actor_handle"] != SELECTED_HANDLE or declaration["source"] != HOST):
        raise ValueError("source identity mismatch")
    body = Body(declaration["actor"])
    validator = observation_validator()
    schema_pin = declaration.get("observation_schema_sha256")
    if schema_pin and schema_pin != sha(Path(__file__).with_name("browser-observation-d108.schema.json").read_bytes()):
        raise ValueError("observation schema pin mismatch")
    previous, observations = "0"*64, []
    lines = (out/"tape.jsonl").read_bytes().splitlines()
    failed, seen_receipts = None, {}
    for seq, line in enumerate(lines):
        event = json.loads(line)
        digest = event.pop("sha256")
        if digest != sha(canonical(event)) or event["previous_sha256"] != previous:
            raise ValueError("tape hash chain mismatch")
        receipt = event["receipt"]
        data = None
        if receipt:
            if not re.fullmatch(r"response-\d{2}\.json", receipt["body_file"]):
                raise ValueError("invalid response filename")
            raw = (out/receipt["body_file"]).read_bytes()
            if sha(raw) != receipt["sha256"] or len(raw) != receipt["bytes"]:
                raise ValueError("response integrity mismatch")
            # An ERROR can occur after successful step recording (e.g. resource
            # exhaustion). Its same receipt is already verified in that case.
            action = event.get("action", event.get("attempted_action"))
            spec = body.spec(action) if event.get("attempted_observation_seq") != seq-1 else None
            if spec is None and receipt["body_file"] not in seen_receipts:
                raise ValueError("unexpected response")
            if spec and receipt["url"] != HOST+spec[0]+"?"+urllib.parse.urlencode(spec[1]):
                raise ValueError("action/request mismatch")
            if receipt["body_file"] in seen_receipts and seen_receipts[receipt["body_file"]] != receipt:
                raise ValueError("inconsistent repeated receipt")
            seen_receipts[receipt["body_file"]] = receipt
        if event.get("event_type") == "ERROR":
            if seq != len(lines)-1 or not isinstance(event["error"], str) or not event["error"]:
                raise ValueError("invalid terminal error")
            failed, previous = event["error"], digest
            continue
        if receipt:
            if receipt["status"] != 200 or receipt["error"] or receipt["truncated"]:
                raise ValueError("failed request used as observation")
            if receipt["received"] != event["observation"]["step_clock"]:
                raise ValueError("receive clock mismatch")
            data = json.loads(raw)
        elif body.spec(event["action"]) is not None:
            raise ValueError("missing response")
        obs = body.apply(event["action"], data, event["observation"]["step_clock"], seq)
        validate_observation(validator, obs)
        if canonical(obs) != canonical(event["observation"]):
            raise ValueError("reconstructed observation mismatch")
        observations.append(canonical(obs))
        previous = digest
    summary = json.loads((out/"summary.json").read_bytes())
    if len(observations) != summary["observations"] or previous != summary["final_chain_sha256"]:
        raise ValueError("seal mismatch")
    if failed != summary.get("error") or len(lines) != summary.get("events", len(observations)):
        raise ValueError("error/event seal mismatch")
    if "response_bytes" in summary and summary["response_bytes"] != sum(r["bytes"] for r in seen_receipts.values()):
        raise ValueError("byte accounting mismatch")
    if failed and summary["status"] != "STOPPED":
        raise ValueError("error marked successful")
    return dict(status="PASS", observations=len(observations),
                events=len(lines), recorded_failure=failed is not None,
                observations_sha256=sha(b"".join(observations)), final_chain_sha256=previous,
                tape_sha256=sha((out/"tape.jsonl").read_bytes()), network_requests=0,
                complete_script=summary["status"] == "PASS")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("capture", "replay"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--actor")
    args = parser.parse_args()
    result = run(args.output, args.actor or "") if args.mode == "capture" else replay(args.output)
    print(json.dumps(result, sort_keys=True))  # counts/hashes only; never social text
    sys.exit(0 if result["status"] == "PASS" else 1)
