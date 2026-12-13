# P2_10 follow-up: ds_hash_table (warm `random`) and interpreter speed

loadavg start [5.2841796875, 7.34228515625, 6.5869140625] end [6.1552734375, 7.24365234375, 6.6064453125]; 3 workers concurrently, so absolute seconds are load-sensitive.

| job | python | status | L | U | t_extract s |
|---|---|---|---|---|---|
| synth U=16 L=800 | 3.11.15 | completed | 800 | 16 | 0.898 |
| synth U=16 L=800 | 3.12.10 | completed | 800 | 16 | 0.972 |
| synth U=16 L=800 | 3.13.5 | completed | 800 | 16 | 1.245 |
| ds_hash_table.py(base) warm=random | 3.11.15 | completed | 3330 | 21 | 26.659 |
| ds_hash_table__sp-1_s0.py(variant) warm=random | 3.11.15 | completed | 3330 | 21 | 26.610 |
| ds_hash_table.py(base) warm=random | 3.12.10 | completed | 3330 | 21 | 28.842 |
| ds_hash_table__sp-1_s0.py(variant) warm=random | 3.12.10 | completed | 3330 | 21 | 28.762 |
| ds_hash_table.py(base) warm=random | 3.13.5 | completed | 3330 | 21 | 36.675 |
| ds_hash_table__sp-1_s0.py(variant) warm=random | 3.13.5 | completed | 3330 | 21 | 36.512 |
