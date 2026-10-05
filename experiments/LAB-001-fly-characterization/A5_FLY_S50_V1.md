# A5 Fly S50 implementation and reproduction

This independently implements frozen A5_PROTOCOL_V1 section 3, the published
circuit-derived reduced PN24 subsystem edition. It is not a full connectome or
author notebook reproduction. KC is OFF. Code D-077 remains immutable after D-078.

`PN24` has one 24-binary64 weight vector initialized to +0.0 per independent run.
Using the shared q/1e6 decoding, every x=max(s-old_w,0) is computed before weight
installation; ascending left-to-right x sum starts at +0.0; r=sum/240 precedes
updates. Strict OBS r>theta requests; SILENCE updates but cannot request.
Separately rounded decay=(1-.01)*old_w, increment=.05*x and their sum install all
new weights. No FMA/reassociation, clipping, hidden repair, cache, hysteresis,
surprise reset, per-pattern bank, family logic, label/request/grant feedback or KC.
First UNKNOWN emits ABSTAIN and freezes numeric state through the scheduled suffix;
only a new independent instance resets. Bounds w/x0..240,r0..1 use diagnostic
tolerance1e-10 and fail on NaN/Inf/excursion without repair. x is transient,
reconstructed outside the controller for logging; it is not persistent history.

The new scripts/a5_s50/ harness reuses the reviewed Windows launch pattern and
adds stage-only metadata revocation. Every real probe/scoring/
selection/replay process verifies AppContainer token and native ACCESS_DENIED5
against original locked/raw/ledger/full/locked-label paths, both sealed builds,
original dev evaluator/labels, repo, other-role input and D-077 Code internals.
No forbidden bytes are consumed. Zero capabilities, no inherited handles,
one-process kill-on-close job and single core; suspend until job/affinity assigned.
Copied/pinned CPython3.14.4 -I -S -B, standard library only and OS-only environment.
Only new external stage ACLs change; original repository/data/runtime are untouched.
Scorer gets anonymous stored dev payloads without labels/IDs. Evaluator gets dev
labels/mapping and hashed Fly scores. Its input is read-only; only own output and
private container OS storage are writable. Profiles are removed on completion.

The actual child first runs a trusted bootstrap before importing the contestant
or evaluator. Host retains raw denial proof outside the child's readable tree,
revokes its probe-config access and removes raw path-bearing output, then releases
the child atomically. The child proves native denial of probe metadata and host
raw proof too. Only sanitized opaque probe indices remain accessible during
controller/evaluator execution; no split/family/run path metadata is available.

Preflight pins source/tests/fixed config, full copied runtime, original Code source
immutability, D-078/D-077/D-076/D-074/D-073 and all336 sealed dev input files. Before
threshold selection, the frozen handoff gate verifies exact336 ordered streams,
mapping/labels/input/source pins, one fixed alpha/beta run, score completeness/
guard/bounds and every measured resource ceiling. It then transfers only hashed
Fly scores. Broker requires the handoff seal before evaluator launch. Source
freeze and trusted Gitblob-checked invocations retain gate provenance.

The single score cycle has no threshold feedback. Candidate pool contains all
known, unquarantined OBS dev scores, including zero-quality-weight F11 twins/F13.
Unique candidates:0,maxscore+1,128 values at floor(j*(M-1)/127),j0..127.
R/L macro7material families, Q macro12stable families use exact D-076 ranges;
F11 twins/F13 have zero quality weight. Fixed causal scheduler grants first4
requests in each64tick window. J=(R+L+1-Q)/3. Qualified R>=.90,L>=.80,Q<=.05
pool is preferred; otherwise select best J and retain CALIBRATION_UNQUALIFIED.
Ties:lowerQ,higherL,higherR,higherthreshold. No parameter-grid tie for Fly.

After immutable selection, two fresh isolated selected replays retain before/after
w,x,r,guard,request/grant/delivery in hexadecimal quality logs without timestamps.
Numeric CPU/guard/full wall/RSS diagnostics are separate. Post-freeze verification
rederives candidate pool, every candidate's objective with an independent full
causal scheduler, qualification/ties, selected replay/state/quality equality,
jitter/SILENCE/UNKNOWN and resource evidence. Both complete quality logs are parsed
and checked against independent PN arithmetic, state/score hashes and exact causal
request/grant/delivery semantics. Verification is not new tuning. Protocol pins
are rechecked on every invocation; replay suffixes are restricted to safe basenames.

Use explicit Python C:\Users\Topkisser\AppData\Local\Python\pythoncore-3.14-64\python.exe.
Run `-m unittest discover -s tests/a5_v1 -p test_fly*.py -v` for synthetic Fly tests.
Read D-079 checkpoint and verify all pins first. For needed selected reproduction:

```powershell
& $referencePython scripts/a5_s50/a5_s50_checkpoint.py replay $stage replay $frozenThetaHex <NEW-suffix>
```

Never invoke score/calibrate/select again or overwrite the original cycle. Preserve
unfavorable families/qualification. User requires state hold/rollback on calibration
or safety failure; no alpha/beta/algorithm/Code repair. Locked execution stays S70;
S60 uses dev only for conformance/fair-input/measurement harness. S50 local timing
is quantized Windows process accounting, not five-repetition locked timing or a
Code/Fly comparative result. No biological/semantic/production advantage is claimed.

As already recorded by D-077/D-078, historical D-074 whole-catalog verification
uses immutable D-074 revision f5ddd8936dbe550b21119dd9658067ca530aec5c because its
flat implementation globs now include genuine later controllers/configs. Original
D-074 files/pins remain unchanged; no locked historical audit is rerun here.
