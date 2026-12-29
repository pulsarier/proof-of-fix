# Windows and Linux replay

We reran the [same 20 PR snapshots](../contracts/CASES.md) with a 60-second limit per probe process. Both systems used the original case packages with the new external runner. The bundled replay.py hash identifies the historical runner. Windows ran the three SymPy cases serially as before. Linux used three workers in an isolated Python container on Ubuntu. These are automated verdicts on focused snapshots.

Run `python benchmark/timeouts/check.py` to compare the recorded results offline.

| Case | Windows | Linux |
|---|---|---|
| [r01](results.json) | confirmed | confirmed |
| [r02](results.json) | passes_both | passes_both |
| [r03](results.json) | confirmed | confirmed |
| [r04](results.json) | confirmed | confirmed |
| [r05](results.json) | confirmed | confirmed |
| [r06](results.json) | spec_changed | spec_changed |
| [r07](results.json) | confirmed | confirmed |
| [r08](results.json) | confirmed | confirmed |
| [r09](results.json) | confirmed | confirmed |
| [r10](results.json) | confirmed | confirmed |
| [r11](results.json) | confirmed | confirmed |
| [r12](results.json) | confirmed | confirmed |
| [r13](results.json) | inconclusive | inconclusive |
| [r14](results.json) | spec_changed | spec_changed |
| [r15](results.json) | confirmed | confirmed |
| [r16](results.json) | confirmed | confirmed |
| [r17](results.json) | confirmed | confirmed |
| [r18](results.json) | inconclusive | inconclusive |
| [r19](results.json) | confirmed | confirmed |
| [r20](results.json) | confirmed | confirmed |
