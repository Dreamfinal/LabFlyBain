# D-180 — V2 locked generation seal

After D179 was pushed, V2 A/B were generated exactly once from retained D175
commitments/secrets.

A visible d0a852b5...8b830
A truth   e98964ef...4f712
B visible 3d6c6c82...45c9d
B truth   688db426...c3dff

Both manifests report Protocol V2. Each batch: 448 episodes, 114688 rows, 112
pair checks, max nuisance BA 0.5.

Independent external-custody verification PASS/errors=[] without emitting
secret/master bytes.

No controller execution or S80 analysis yet.

Exact next: commit/push D180, then Code9/Fly1 one pass on A and B.
