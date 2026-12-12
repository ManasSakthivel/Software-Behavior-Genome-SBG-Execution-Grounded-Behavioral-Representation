# P2_10 synthetic extractor microbenchmark (extract_temporal only, 120 s cap)

| U | L | status | t_extract s | C(U,2)L^2 | ns/step |
|---|---|---|---|---|---|
| 4 | 200 | completed | 0.009 | 2.39e+05 | 37.3 |
| 4 | 400 | completed | 0.037 | 9.58e+05 | 38.6 |
| 4 | 800 | completed | 0.146 | 3.84e+06 | 38.1 |
| 4 | 1600 | completed | 0.566 | 1.54e+07 | 36.9 |
| 4 | 3200 | completed | 2.222 | 6.14e+07 | 36.2 |
| 8 | 200 | completed | 0.032 | 1.11e+06 | 28.8 |
| 8 | 400 | completed | 0.141 | 4.47e+06 | 31.6 |
| 8 | 800 | completed | 0.583 | 1.79e+07 | 32.6 |
| 8 | 1600 | completed | 2.239 | 7.16e+07 | 31.3 |
| 8 | 3200 | completed | 9.100 | 2.87e+08 | 31.7 |
| 16 | 200 | completed | 0.120 | 4.78e+06 | 25.0 |
| 16 | 400 | completed | 0.537 | 1.92e+07 | 28.0 |
| 16 | 800 | completed | 2.284 | 7.67e+07 | 29.8 |
| 16 | 1600 | completed | 9.195 | 3.07e+08 | 30.0 |
| 16 | 3200 | completed | 37.430 | 1.23e+09 | 30.5 |
| 32 | 200 | completed | 0.456 | 1.97e+07 | 23.1 |
| 32 | 400 | completed | 2.155 | 7.92e+07 | 27.2 |
| 32 | 800 | completed | 9.273 | 3.17e+08 | 29.2 |
| 32 | 1600 | completed | 38.247 | 1.27e+09 | 30.1 |
| 32 | 3200 | timeout_in_extractor |  | 5.08e+09 |  |
| 64 | 200 | completed | 1.798 | 8.02e+07 | 22.4 |
| 64 | 400 | completed | 8.603 | 3.22e+08 | 26.7 |
| 64 | 800 | completed | 38.213 | 1.29e+09 | 29.7 |
| 64 | 1600 | timeout_in_extractor |  | 5.16e+09 |  |
| 64 | 3200 | timeout_in_extractor |  | 2.06e+10 |  |
