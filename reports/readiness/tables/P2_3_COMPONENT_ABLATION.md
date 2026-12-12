# P2.3 Component ablation (EXPLORATORY)

Frozen combiner sbg_v5 = 0.50 v3 + 0.25 temporal + 0.25 state; no refitting. Program-cluster bootstrap, seed 42, 2000 resamples. Delta = configuration minus full SBG V5 (paired cluster bootstrap).

## V9c-val (432 pairs, 11 programs)

| configuration | AUROC | 95% CI | exact-zero rate | delta vs full | delta 95% CI |
|---|---|---|---|---|---|
| single_full_sbg_v5(frozen) | 0.7514 | [0.7063, 0.7936] | 0.370 | - | - |
| full_recombined | 0.7514 | [0.7063, 0.7936] | 0.370 | - | - |
| single_v3 | 0.7399 | [0.6984, 0.7793] | 0.407 | -0.0115 | [-0.0219, +0.0002] |
| single_temporal | 0.6188 | [0.5551, 0.6972] | 0.736 | -0.1325 | [-0.1766, -0.0802] |
| single_state | 0.7624 | [0.6977, 0.8079] | 0.498 | +0.0110 | [-0.0240, +0.0404] |
| loo_drop_v3(temporal+state) | 0.7505 | [0.6893, 0.7979] | 0.498 | -0.0009 | [-0.0289, +0.0227] |
| loo_drop_temporal(v3+state) | 0.7571 | [0.7133, 0.7962] | 0.370 | +0.0057 | [+0.0002, +0.0133] |
| loo_drop_state(v3+temporal) | 0.7362 | [0.6939, 0.7776] | 0.407 | -0.0152 | [-0.0261, -0.0021] |

## V10 (638 pairs, 19 programs)

| configuration | AUROC | 95% CI | exact-zero rate | delta vs full | delta 95% CI |
|---|---|---|---|---|---|
| single_full_sbg_v5(frozen) | 0.8968 | [0.8629, 0.9216] | 0.346 | - | - |
| full_recombined | 0.8968 | [0.8629, 0.9216] | 0.346 | - | - |
| single_v3 | 0.8817 | [0.8433, 0.9112] | 0.356 | -0.0150 | [-0.0268, -0.0053] |
| single_temporal | 0.8070 | [0.7246, 0.8805] | 0.583 | -0.0898 | [-0.1539, -0.0318] |
| single_state | 0.9171 | [0.8933, 0.9379] | 0.447 | +0.0203 | [+0.0069, +0.0387] |
| loo_drop_v3(temporal+state) | 0.9053 | [0.8691, 0.9331] | 0.447 | +0.0085 | [+0.0027, +0.0158] |
| loo_drop_temporal(v3+state) | 0.9036 | [0.8774, 0.9241] | 0.346 | +0.0068 | [-0.0008, +0.0186] |
| loo_drop_state(v3+temporal) | 0.8821 | [0.8401, 0.9129] | 0.356 | -0.0146 | [-0.0237, -0.0059] |

