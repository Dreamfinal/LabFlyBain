# D-171 — V2 historical pin correction

D170 blocked D169 only because historical tracked-artifact pins were based on
checkout bytes.

D171 copies D169 V2 scientific rules unchanged and replaces every historical pin
with Git-clean committed blob byte length, SHA-256 and blob SHA-1 at commit
2d5c39e.

No V2 implementation/secret/commitment/batch/run exists.

Exact next: D172 independent semantics+pin review before activation.
