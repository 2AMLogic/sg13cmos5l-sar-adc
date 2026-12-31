Point: vcm50, ff/1.320V/-40C, source overrides none.

Circuit SHA-256 `aa71bf28d152c69505bd1aeaf427d8390f379bce6f00afa06daaef7886e267e1`. 17965 saved timepoints through 410.000 ns.

## Entry to DONE after code 512 (conversion 2)

34 unique plates flagged.

| Path pair | Plates flagged |
|---|---|
| cm+rn | 6 (n_t01, p_b1, p_b16, p_b2, p_b4, p_b8) |
| in+cm | 34 (n_t01, n_t02, n_t03, n_t04, n_t05, n_t06, n_t07, n_t08, n_t09, n_t10, n_t11, n_t12, n_t13, n_t14, n_t15, p_b1, p_b16, p_b2, p_b4, p_b8, p_t02, p_t03, p_t04, p_t05, p_t06, p_t07, p_t08, p_t09, p_t10, p_t11, p_t12, p_t13, p_t14, p_t15) |
| in+rn | 6 (n_t01, p_b1, p_b16, p_b2, p_b4, p_b8) |

| Plate | Flagged span | Witness time (ns) | Plate (V) | Path overdrives (V) | Enclosing clear samples apart (ps) |
|---|---|---|---|---|---|
| p_b4 | 123.88 ps (620 samples) | 296.17741 | -0.289 | in 0.291, rn 0.290 | 124.12 |
| p_b4 | 113.88 ps (570 samples) | 296.17771 | -0.289 | cm 0.290, rn 0.290 | 114.12 |
| p_b4 | 118.24 ps (592 samples) | 296.22441 | -0.283 | in 0.298, cm 0.294 | 118.65 |

| Flag | Path | Gate | V | Other channel terminal | V |
|---|---|---|---:|---|---:|
| in+rn | in | en_in_b4 | +0.00165 | in_p | +0.49836 |
| in+rn | rn | en_lo_b4 | +0.00046 | vrefn | -0.00000 |
| cm+rn | cm | g_p_b4v | +0.00060 | vcmn | +0.16923 |
| cm+rn | rn | en_lo_b4 | +0.00046 | vrefn | -0.00000 |
| in+cm | in | en_in_b4 | +0.01504 | in_p | +0.37110 |
| in+cm | cm | g_p_b4v | +0.01117 | vcmn | +0.34473 |

## Entry to DONE after code 341 (conversion 3)

18 unique plates flagged.

| Path pair | Plates flagged |
|---|---|
| in+cm | 18 (n_t06, n_t08, n_t09, n_t10, n_t11, n_t12, n_t13, n_t14, n_t15, p_t06, p_t08, p_t09, p_t10, p_t11, p_t12, p_t13, p_t14, p_t15) |

| Plate | Flagged span | Witness time (ns) | Plate (V) | Path overdrives (V) | Enclosing clear samples apart (ps) |
|---|---|---|---|---|---|
| p_t06 | 16.00 ps (81 samples) | 396.19471 | +0.207 | in 0.329, cm 0.330 | 16.35 |

| Flag | Path | Gate | V | Other channel terminal | V |
|---|---|---|---:|---|---:|
| in+cm | in | en_in_t06 | +0.53662 | in_p | +0.34296 |
| in+cm | cm | g_p_t06v | +0.53703 | vcmn | +0.30593 |

Parking PMOS XMpkp_p_b4 peak |VGS| 1.71993 V at 96.23741 ns. Gate +1.44776 V, source -0.27217 V.
