| Bench | Pin points complete | Gap points complete | Fleet job(s) |
|---|---|---|---|
| ref0 | 1 / 45 | 1 / 45 | — |
| drive | 1 / 45 | 1 / 45 | — |
| vcm50 | 2 / 45 | 2 / 45 | — |
| ref400 | 2 / 45 | 2 / 45 | — |

## Incomplete or failed points

- ref0: 44 missing points: tt/1.080V/-40C, tt/1.080V/27C, tt/1.080V/125C, tt/1.200V/-40C, tt/1.200V/27C, tt/1.200V/125C, tt/1.320V/-40C, tt/1.320V/27C, tt/1.320V/125C, ff/1.080V/-40C, ff/1.080V/27C, ff/1.080V/125C, ff/1.200V/-40C, ff/1.200V/27C, ff/1.200V/125C, ff/1.320V/27C, ff/1.320V/125C, ss/1.080V/-40C, ss/1.080V/27C, ss/1.080V/125C, ss/1.200V/-40C, ss/1.200V/27C, ss/1.200V/125C, ss/1.320V/-40C, ss/1.320V/27C, ss/1.320V/125C, fs/1.080V/-40C, fs/1.080V/27C, fs/1.080V/125C, fs/1.200V/-40C, fs/1.200V/27C, fs/1.200V/125C, fs/1.320V/-40C, fs/1.320V/27C, fs/1.320V/125C, sf/1.080V/-40C, sf/1.080V/27C, sf/1.080V/125C, sf/1.200V/-40C, sf/1.200V/27C, sf/1.200V/125C, sf/1.320V/-40C, sf/1.320V/27C, sf/1.320V/125C
- drive: 44 missing points: tt/1.080V/-40C, tt/1.080V/27C, tt/1.080V/125C, tt/1.200V/-40C, tt/1.200V/27C, tt/1.200V/125C, tt/1.320V/-40C, tt/1.320V/27C, tt/1.320V/125C, ff/1.080V/-40C, ff/1.080V/27C, ff/1.080V/125C, ff/1.200V/-40C, ff/1.200V/27C, ff/1.200V/125C, ff/1.320V/27C, ff/1.320V/125C, ss/1.080V/-40C, ss/1.080V/27C, ss/1.080V/125C, ss/1.200V/-40C, ss/1.200V/27C, ss/1.200V/125C, ss/1.320V/-40C, ss/1.320V/27C, ss/1.320V/125C, fs/1.080V/-40C, fs/1.080V/27C, fs/1.080V/125C, fs/1.200V/-40C, fs/1.200V/27C, fs/1.200V/125C, fs/1.320V/-40C, fs/1.320V/27C, fs/1.320V/125C, sf/1.080V/-40C, sf/1.080V/27C, sf/1.080V/125C, sf/1.200V/-40C, sf/1.200V/27C, sf/1.200V/125C, sf/1.320V/-40C, sf/1.320V/27C, sf/1.320V/125C
- vcm50: 43 missing points: tt/1.080V/-40C, tt/1.080V/27C, tt/1.080V/125C, tt/1.200V/-40C, tt/1.200V/27C, tt/1.200V/125C, tt/1.320V/-40C, tt/1.320V/27C, tt/1.320V/125C, ff/1.080V/-40C, ff/1.080V/27C, ff/1.080V/125C, ff/1.200V/-40C, ff/1.200V/27C, ff/1.200V/125C, ff/1.320V/27C, ff/1.320V/125C, ss/1.080V/-40C, ss/1.080V/27C, ss/1.080V/125C, ss/1.200V/-40C, ss/1.200V/27C, ss/1.200V/125C, ss/1.320V/-40C, ss/1.320V/27C, fs/1.080V/-40C, fs/1.080V/27C, fs/1.080V/125C, fs/1.200V/-40C, fs/1.200V/27C, fs/1.200V/125C, fs/1.320V/-40C, fs/1.320V/27C, fs/1.320V/125C, sf/1.080V/-40C, sf/1.080V/27C, sf/1.080V/125C, sf/1.200V/-40C, sf/1.200V/27C, sf/1.200V/125C, sf/1.320V/-40C, sf/1.320V/27C, sf/1.320V/125C
- ref400: 43 missing points: tt/1.080V/-40C, tt/1.080V/27C, tt/1.080V/125C, tt/1.200V/-40C, tt/1.200V/27C, tt/1.200V/125C, tt/1.320V/-40C, tt/1.320V/27C, tt/1.320V/125C, ff/1.080V/-40C, ff/1.080V/27C, ff/1.080V/125C, ff/1.200V/-40C, ff/1.200V/27C, ff/1.200V/125C, ff/1.320V/27C, ff/1.320V/125C, ss/1.080V/-40C, ss/1.080V/27C, ss/1.080V/125C, ss/1.200V/-40C, ss/1.200V/27C, ss/1.200V/125C, ss/1.320V/-40C, ss/1.320V/27C, ss/1.320V/125C, fs/1.080V/-40C, fs/1.080V/27C, fs/1.080V/125C, fs/1.200V/-40C, fs/1.200V/27C, fs/1.200V/125C, fs/1.320V/-40C, fs/1.320V/27C, fs/1.320V/125C, sf/1.080V/-40C, sf/1.080V/27C, sf/1.080V/125C, sf/1.200V/-40C, sf/1.200V/27C, sf/1.200V/125C, sf/1.320V/27C, sf/1.320V/125C

## Terminal voltages (assumed limit 1.65 V)

| Devices | Pair | Largest measured (V) | Device | At | Over limit |
|---|---|---|---|---|---|
| VCM switch | VDS | 0.755 | cm_p_b16 | vcm50 ff/1.320V/-40C | no |
| VCM switch | VGB | 1.693 | cm_n_b1 | ref400 sf/1.320V/-40C | **yes** |
| VCM switch | VGD | 1.225 | cm_n_dum | vcm50 ff/1.320V/-40C | no |
| VCM switch | VGS | 1.211 | cm_n_dum | ref0 ff/1.320V/-40C | no |
| VREFN switch | VDS | 1.372 | rn_p_t15 | ref400 ff/1.320V/-40C | no |
| VREFN switch | VGB | 1.372 | rn_p_b1 | ref400 sf/1.320V/-40C | no |
| VREFN switch | VGD | 1.371 | rn_p_b1 | ref400 sf/1.320V/-40C | no |
| VREFN switch | VGS | 1.371 | rn_p_b1 | ref400 sf/1.320V/-40C | no |
| VREFP switch | VDS | 1.514 | rp_n_t15 | ref400 ff/1.320V/-40C | no |
| VREFP switch | VGB | 1.370 | rp_n_b16 | vcm50 ff/1.320V/-40C | no |
| VREFP switch | VGD | 1.130 | rp_p_t04 | ref400 ff/1.320V/-40C | no |
| VREFP switch | VGS | 1.608 | rp_p_b4 | vcm50 ff/1.320V/-40C | no |
| parking NMOS | VDS | 0.862 | pkn_n_b2 | vcm50 ff/1.320V/-40C | no |
| parking NMOS | VGB | 1.413 | pkn_p_b8 | ref400 sf/1.320V/-40C | no |
| parking NMOS | VGD | 1.391 | pkn_n_b8 | ref400 ff/1.320V/-40C | no |
| parking NMOS | VGS | 1.539 | pkn_p_b16 | vcm50 ff/1.320V/-40C | no |
| parking PMOS | VDS | 0.862 | pkp_n_b2 | vcm50 ff/1.320V/-40C | no |
| parking PMOS | VGB | 1.413 | pkp_p_b1 | ref400 sf/1.320V/-40C | no |
| parking PMOS | VGD | 1.458 | pkp_n_b8 | ref400 sf/1.320V/-40C | no |
| parking PMOS | VGS | 1.710 | pkp_p_b4 | vcm50 ff/1.320V/-40C | **yes** |
| top-plate park | VDS | 0.461 | tpk_n | vcm50 ff/1.320V/-40C | no |
| top-plate park | VGB | 1.357 | tpk_p | ref400 sf/1.320V/-40C | no |
| top-plate park | VGD | 1.163 | tpk_p | vcm50 ff/1.320V/-40C | no |
| top-plate park | VGS | 1.103 | tpk_n | vcm50 ff/1.320V/-40C | no |

## Input path off to VCM switch on, first trial edge

All 21 plates per side (dummy included), conversions 1 to 3, 0.5 crossings. The minima use corners with a valid pair for every plate and conversion.

| Bench | Smallest measured gap (ps) | Plate | At |
|---|---|---|---|
| ref0 | 67.27 | n dum, conv 1 | ff/1.320V/-40C |
| drive | 51.35 | n dum, conv 1 | ff/1.320V/-40C |
| vcm50 | 33.58 | n dum, conv 1 | ff/1.320V/-40C |
| ref400 | 67.27 | n dum, conv 1 | ff/1.320V/-40C |
