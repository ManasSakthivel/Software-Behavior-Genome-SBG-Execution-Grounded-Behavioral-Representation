# P2_10 scaling fits and predictions

## synthetic_extractor_only (n=19, points with t >= 0.05 s)
- A_lnt=a+b*lnL+c*lnU: {"a": -18.5903383563733, "exp_L": 2.068227626868929, "exp_U": 2.0029848623639794, "R2": 0.9990341057422844}
- B_lnt=a+s*ln(C(U,2)*L^2): {"a": -17.18089427738948, "slope": 0.991698131649419, "R2": 0.9944067034192454}
- sec_per_inner_step_median: 2.995058909863589e-08
- sec_per_inner_step_min_max: [2.240932776486587e-08, 3.8089430539048084e-08]

## real_programs_extractor_only (n=8, points with t >= 0.05 s)
- A_lnt=a+b*lnL+c*lnU: {"a": -18.715954605821555, "exp_L": 2.0200855999000584, "exp_U": 1.9498216536017599, "R2": 0.9999461294716825}
- B_lnt=a+s*ln(C(U,2)*L^2): {"a": -17.69151261582912, "slope": 0.9863272461456942, "R2": 0.9994773647616587}
- sec_per_inner_step_median: 1.634026276244716e-08
- sec_per_inner_step_min_max: [1.438489037703066e-08, 1.7113407153536094e-08]

## real_programs_pre_extractor(load+trace+v3 genome) (n=6, points with t >= 0.05 s)
- A_lnt=a+b*lnL+c*lnU: {"a": -2.1544391065319517, "exp_L": 0.028159970161462433, "exp_U": -0.09359619332303548, "R2": 0.5010569996799183}
- B_lnt=a+s*ln(C(U,2)*L^2): {"a": -1.8776143342201919, "slope": -0.01836487142866026, "R2": 0.4734857534393654}
- sec_per_inner_step_median: 4.08361674394244e-12
- sec_per_inner_step_min_max: [2.9418897962101205e-12, 1.0347372810369912e-05]

## Counts
{"measured_total": 37, "completed": 32, "timeouts": 4, "synthetic_cells": 25, "synthetic_timeouts": 3}

## Predicted extractor time from the synthetic fit (PREDICTED, not measured)

| dataset | pred sum s | recorded wall_time_s | #prog >60 s | #prog >120 s |
|---|---|---|---|---|
| published/test | 3484.5 | 1562.6 | 37 | 1 |
| output_free_v6/test (757 prog) | 19.9 | 1228.0 | 0 | 0 |
| output_free_v6/v6test | 12.9 | 941.2 | 0 | 0 |
| output_free_v7/v6dev | 101.7 | 78.5 | 0 | 0 |
| output_free_v7/v6train | 3.2 | 862.7 | 0 | 0 |
| output_free_v8/dev | 1.6 | 25.5 | 0 | 0 |
| output_free_v8/v8dev | 1.6 | 26.2 | 0 | 0 |
| output_free_v8/v8devrescore | 1.2 | 24.1 | 0 | 0 |

### Programs predicted over 60 s (top 25 per dataset: pred s, file, L, U)

- published/test: 918.6s ds_hash_table.py (L=3325,U=75); 69.7s ds_hash_table__sp-9_s2.py (L=3330,U=21); 69.7s ds_hash_table__sp-9_s1.py (L=3330,U=21); 69.7s ds_hash_table__sp-9_s0.py (L=3330,U=21); 69.7s ds_hash_table__sp-6_s2.py (L=3330,U=21); 69.7s ds_hash_table__sp-6_s1.py (L=3330,U=21); 69.7s ds_hash_table__sp-6_s0.py (L=3330,U=21); 69.7s ds_hash_table__sp-4_s2.py (L=3330,U=21); 69.7s ds_hash_table__sp-4_s1.py (L=3330,U=21); 69.7s ds_hash_table__sp-4_s0.py (L=3330,U=21); 69.7s ds_hash_table__sp-2_s2.py (L=3330,U=21); 69.7s ds_hash_table__sp-1_s0.py (L=3330,U=21); 69.7s ds_hash_table__sp-12_s2.py (L=3330,U=21); 69.7s ds_hash_table__sp-12_s1.py (L=3330,U=21); 69.7s ds_hash_table__sp-12_s0.py (L=3330,U=21); 69.7s ds_hash_table__sp-10_s2.py (L=3330,U=21); 69.7s ds_hash_table__sp-10_s1.py (L=3330,U=21); 69.7s ds_hash_table__sp-10_s0.py (L=3330,U=21); 69.7s ds_hash_table__sc9_s2_p0.py (L=3330,U=21); 69.7s ds_hash_table__sc9_s1_p0.py (L=3330,U=21); 69.7s ds_hash_table__sc9_s0_p0.py (L=3330,U=21); 69.7s ds_hash_table__sc5_s2_p0.py (L=3330,U=21); 69.7s ds_hash_table__sc5_s1_p0.py (L=3330,U=21); 69.7s ds_hash_table__sc5_s0_p0.py (L=3330,U=21); 69.7s ds_hash_table__sc3_s2_p0.py (L=3330,U=21)
- output_free_v6/test (757 prog): 
- output_free_v6/v6test: 
- output_free_v7/v6dev: 
- output_free_v7/v6train: 
- output_free_v8/dev: 
- output_free_v8/v8dev: 
- output_free_v8/v8devrescore: 
