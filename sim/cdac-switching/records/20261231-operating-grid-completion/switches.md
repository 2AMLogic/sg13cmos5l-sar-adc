# CDAC switch and drive measurements

Circuit SHA-256 `aa71bf28d152c69505bd1aeaf427d8390f379bce6f00afa06daaef7886e267e1`. Fast clocks 6.25 ns, slow clock 12.5 ns. 45/45 validated slow references.

## ref0

Complete points 45/45. Every complete point covers 666 MOS devices, 82 drive nets and 126 first-trial handovers.

| Group | Pair | Peak (V) | Device | Corner | Over 1.65 V |
|---|---|---:|---|---|---|
| VCM booster | VDS | 1.55212 | XMpx_n_b4v | ss/1.320V/-40C | no |
| VCM booster | VGB | 1.60797 | XMn4_p_t05v | sf/1.320V/-40C | no |
| VCM booster | VGD | 1.54975 | XMpx_n_b4v | ss/1.320V/-40C | no |
| VCM booster | VGS | 1.55878 | XMn7_n_b4v | ss/1.320V/-40C | no |
| VCM switch | VDS | 0.62403 | XMcm_p_b4 | ff/1.320V/-40C | no |
| VCM switch | VGB | 1.60797 | XMcm_p_t05 | sf/1.320V/-40C | no |
| VCM switch | VGD | 1.10797 | XMcm_p_t05 | sf/1.320V/-40C | no |
| VCM switch | VGS | 1.16167 | XMcm_n_t09 | sf/1.320V/-40C | no |
| VREFN switch | VDS | 1.12402 | XMrn_p_b4 | ff/1.320V/-40C | no |
| VREFN switch | VGB | 1.37466 | XMrn_p_b1 | ss/1.320V/-40C | no |
| VREFN switch | VGD | 1.37466 | XMrn_p_b1 | ss/1.320V/-40C | no |
| VREFN switch | VGS | 1.37416 | XMrn_p_b1 | ss/1.320V/-40C | no |
| VREFP switch | VDS | 1.05912 | XMrp_n_t01 | sf/1.080V/-40C | no |
| VREFP switch | VGB | 1.39663 | XMrp_n_b1 | fs/1.320V/-40C | no |
| VREFP switch | VGD | 1.07671 | XMrp_p_b1 | fs/1.200V/-40C | no |
| VREFP switch | VGS | 1.37956 | XMrp_n_b4 | ff/1.320V/-40C | no |
| clamp booster | VDS | 1.37844 | XMn7_pc | sf/1.320V/-40C | no |
| clamp booster | VGB | 1.59560 | XMn4_nc | ss/1.320V/-40C | no |
| clamp booster | VGD | 1.37818 | XMp3_nc | sf/1.320V/-40C | no |
| clamp booster | VGS | 1.39020 | XMn7_nc | ss/1.320V/-40C | no |
| input booster | VDS | 1.50347 | XMpx_n | sf/1.320V/-40C | no |
| input booster | VGB | 1.37222 | XMn1_p | sf/1.320V/-40C | no |
| input booster | VGD | 1.50695 | XMpx_n | sf/1.320V/-40C | no |
| input booster | VGS | 1.51948 | XMn7_n | sf/1.320V/-40C | no |
| input switch | VDS | 0.68930 | XMin_p_b8 | fs/1.080V/-40C | no |
| input switch | VGB | 1.22073 | XMin_n_t01 | sf/1.320V/-40C | no |
| input switch | VGD | 1.20954 | XMin_n_t01 | ff/1.320V/125C | no |
| input switch | VGS | 1.21481 | XMin_n_b8 | ff/1.320V/125C | no |
| parking NMOS | VDS | 0.68930 | XMpkn_p_b8 | fs/1.080V/-40C | no |
| parking NMOS | VGB | 1.41368 | XMpkn_p_b8 | sf/1.320V/-40C | no |
| parking NMOS | VGD | 1.36802 | XMpkn_n_b16 | sf/1.320V/-40C | no |
| parking NMOS | VGS | 1.37481 | XMpkn_n_b16 | sf/1.320V/-40C | no |
| parking PMOS | VDS | 0.68930 | XMpkp_p_b8 | fs/1.080V/-40C | no |
| parking PMOS | VGB | 1.42749 | XMpkp_p_dum | ss/1.320V/-40C | no |
| parking PMOS | VGD | 1.46291 | XMpkp_n_dum | fs/1.320V/-40C | no |
| parking PMOS | VGS | 1.52542 | XMpkp_p_b1 | ss/1.320V/-40C | no |
| top-plate clamp | VDS | 0.43906 | XMms_pc | fs/1.320V/-40C | no |
| top-plate clamp | VGB | 1.59560 | XMms_nc | ss/1.320V/-40C | no |
| top-plate clamp | VGD | 1.09560 | XMms_nc | ss/1.320V/-40C | no |
| top-plate clamp | VGS | 1.12212 | XMms_pc | ss/1.320V/125C | no |
| top-plate park | VDS | 0.43906 | XMtpk_p | fs/1.320V/-40C | no |
| top-plate park | VGB | 1.36018 | XMtpk_p | ss/1.320V/-40C | no |
| top-plate park | VGD | 0.86018 | XMtpk_p | ss/1.320V/-40C | no |
| top-plate park | VGS | 1.08304 | XMtpk_n | ss/1.320V/-40C | no |

| Timing | Extreme | ps | Plate | Corner |
|---|---|---:|---|---|
| input off to VCM on | min | 19.42 | n dum, conv 1 | ff/1.320V/125C |
| input off to VCM on | max | 649.79 | p b16, conv 1 | ss/1.080V/-40C |
| clamp off to input off | min | 183.29 | p b1, conv 1 | ff/1.320V/-40C |
| clamp off to input off | max | 578.74 | n dum, conv 1 | ss/1.080V/125C |

Most plates with simultaneous paths 0. Largest parking monitor 0. Correct trial gates 45/45.

| Source | Largest magnitude of net charge, first trial to IDLE (pC) | Corner | Code |
|---|---:|---|---:|
| VREFP | 2.654 | tt/1.320V/-40C | 341 |
| VREFN | 2.389 | ff/1.080V/125C | 341 |
| VCM | 10.199 | fs/1.320V/125C | 512 |

Largest signed switched p-well minus VDD isolation tub potential -0.08045 V (XMn8_p, vddr, ff/1.080V/-40C).

Largest signed switched p-well minus channel terminal potential +0.09854 V (XMin_n_t01, bp_n_t01, ss/1.080V/-40C).

Latest first crossing into an intended level 2.290 ns after its clock edge (en_cm_t06, ss/1.080V/125C, conv 3 code 341 trial 5).

Extra excursions cross half the corner supply away from a requested level and return before the next requested change. Width is between interpolated crossings. For each strobe schedule, the residual is the total absolute input-referred error at the first graded strobe in that conversion at or after the departure. The counts give excursions still active at that strobe. Startup has no graded strobe.

| Drive | Corners | Excursions | Longest (ps) | Corner and cycle | Active at a / b | Worst a / b residual (LSB) |
|---|---:|---:|---:|---|---:|---|
| en_cm_t07 | 45 | 45 | 241.46 | ss/1.080V/125C, conv 3 code 341 trial 5 | 0 / 0 | 0.0415 / 0.0066 |
| en_hi_t01 | 45 | 90 | 222.81 | ss/1.080V/125C, conv 0 code 512 trial 3 | 0 / 0 | 0.0343 / 0.0245 |
| en_hi_t02 | 45 | 90 | 222.61 | ss/1.080V/125C, conv 0 code 512 trial 3 | 0 / 0 | 0.0343 / 0.0245 |
| en_hi_t03 | 45 | 90 | 222.81 | ss/1.080V/125C, conv 0 code 512 trial 3 | 0 / 0 | 0.0343 / 0.0245 |
| en_lo_b16 | 45 | 90 | 200.66 | ss/1.080V/-40C, conv 0 code 512 trial 7 | 0 / 0 | 0.0235 / 0.0241 |

0 unmatched intended levels or edge departures.

## drive5

Complete points 45/45. Every complete point covers 666 MOS devices, 82 drive nets and 126 first-trial handovers.

| Group | Pair | Peak (V) | Device | Corner | Over 1.65 V |
|---|---|---:|---|---|---|
| VCM booster | VDS | 1.55330 | XMpx_n_b4v | ss/1.320V/-40C | no |
| VCM booster | VGB | 1.60746 | XMn4_p_t06v | sf/1.320V/-40C | no |
| VCM booster | VGD | 1.55129 | XMpx_n_b4v | ss/1.320V/-40C | no |
| VCM booster | VGS | 1.55900 | XMn7_n_b4v | ss/1.320V/-40C | no |
| VCM switch | VDS | 0.63590 | XMcm_p_b8 | ff/1.320V/-40C | no |
| VCM switch | VGB | 1.60746 | XMcm_p_t06 | sf/1.320V/-40C | no |
| VCM switch | VGD | 1.10822 | XMcm_p_t05 | sf/1.320V/-40C | no |
| VCM switch | VGS | 1.15227 | XMcm_n_t02 | sf/1.320V/125C | no |
| VREFN switch | VDS | 1.13639 | XMrn_p_b4 | ff/1.320V/-40C | no |
| VREFN switch | VGB | 1.37468 | XMrn_p_b1 | ss/1.320V/-40C | no |
| VREFN switch | VGD | 1.37455 | XMrn_p_b4 | ss/1.320V/-40C | no |
| VREFN switch | VGS | 1.37493 | XMrn_p_b4 | ss/1.320V/-40C | no |
| VREFP switch | VDS | 1.11642 | XMrp_n_b16 | ff/1.320V/-40C | no |
| VREFP switch | VGB | 1.39664 | XMrp_n_b1 | fs/1.320V/-40C | no |
| VREFP switch | VGD | 1.07657 | XMrp_p_b1 | fs/1.200V/-40C | no |
| VREFP switch | VGS | 1.41959 | XMrp_p_b4 | ff/1.320V/-40C | no |
| clamp booster | VDS | 1.37844 | XMn7_pc | sf/1.320V/-40C | no |
| clamp booster | VGB | 1.59564 | XMn4_nc | ss/1.320V/-40C | no |
| clamp booster | VGD | 1.37818 | XMp3_nc | sf/1.320V/-40C | no |
| clamp booster | VGS | 1.39022 | XMn7_nc | ss/1.320V/-40C | no |
| input booster | VDS | 1.50379 | XMpx_n | sf/1.320V/-40C | no |
| input booster | VGB | 1.37220 | XMn1_p | sf/1.320V/-40C | no |
| input booster | VGD | 1.50729 | XMpx_n | sf/1.320V/-40C | no |
| input booster | VGS | 1.51977 | XMn7_n | sf/1.320V/-40C | no |
| input switch | VDS | 0.71886 | XMin_n_b2 | fs/1.320V/-40C | no |
| input switch | VGB | 1.21977 | XMin_n_t01 | sf/1.320V/27C | no |
| input switch | VGD | 1.20998 | XMin_n_t01 | ff/1.320V/125C | no |
| input switch | VGS | 1.21585 | XMin_n_b8 | ff/1.320V/125C | no |
| parking NMOS | VDS | 0.71886 | XMpkn_n_b2 | fs/1.320V/-40C | no |
| parking NMOS | VGB | 1.41362 | XMpkn_p_b8 | sf/1.320V/-40C | no |
| parking NMOS | VGD | 1.37414 | XMpkn_n_b4 | ff/1.320V/-40C | no |
| parking NMOS | VGS | 1.39966 | XMpkn_p_b16 | tt/1.320V/-40C | no |
| parking PMOS | VDS | 0.71886 | XMpkp_n_b2 | fs/1.320V/-40C | no |
| parking PMOS | VGB | 1.42356 | XMpkp_p_dum | ss/1.320V/-40C | no |
| parking PMOS | VGD | 1.48624 | XMpkp_n_b4 | ss/1.320V/-40C | no |
| parking PMOS | VGS | 1.56619 | XMpkp_p_b2 | ss/1.320V/-40C | no |
| top-plate clamp | VDS | 0.44274 | XMms_pc | fs/1.320V/-40C | no |
| top-plate clamp | VGB | 1.59564 | XMms_nc | ss/1.320V/-40C | no |
| top-plate clamp | VGD | 1.09549 | XMms_nc | ss/1.320V/-40C | no |
| top-plate clamp | VGS | 1.12231 | XMms_pc | ss/1.320V/125C | no |
| top-plate park | VDS | 0.44274 | XMtpk_p | fs/1.320V/-40C | no |
| top-plate park | VGB | 1.35998 | XMtpk_p | ss/1.320V/-40C | no |
| top-plate park | VGD | 0.91190 | XMtpk_p | ff/1.320V/-40C | no |
| top-plate park | VGS | 1.08184 | XMtpk_n | ss/1.320V/-40C | no |

| Timing | Extreme | ps | Plate | Corner |
|---|---|---:|---|---|
| input off to VCM on | min | 19.38 | n dum, conv 1 | ff/1.320V/125C |
| input off to VCM on | max | 640.75 | n b16, conv 3 | ss/1.080V/-40C |
| clamp off to input off | min | 182.51 | p b1, conv 1 | ff/1.320V/-40C |
| clamp off to input off | max | 578.54 | n dum, conv 1 | ss/1.080V/125C |

Most plates with simultaneous paths 0. Largest parking monitor 0. Correct trial gates 45/45.

| Source | Largest magnitude of net charge, first trial to IDLE (pC) | Corner | Code |
|---|---:|---|---:|
| VREFP | 2.654 | ff/1.080V/125C | 341 |
| VREFN | 2.363 | ff/1.080V/125C | 341 |
| VCM | 9.603 | fs/1.320V/125C | 512 |

Largest signed switched p-well minus VDD isolation tub potential -0.08047 V (XMn8_p, vddr, sf/1.080V/-40C).

Largest signed switched p-well minus channel terminal potential +0.09940 V (XMin_p_b4, bp_p_b4, ff/1.320V/-40C).

Latest first crossing into an intended level 2.289 ns after its clock edge (en_cm_t06, ss/1.080V/125C, conv 3 code 341 trial 5).

Extra excursions cross half the corner supply away from a requested level and return before the next requested change. Width is between interpolated crossings. For each strobe schedule, the residual is the total absolute input-referred error at the first graded strobe in that conversion at or after the departure. The counts give excursions still active at that strobe. Startup has no graded strobe.

| Drive | Corners | Excursions | Longest (ps) | Corner and cycle | Active at a / b | Worst a / b residual (LSB) |
|---|---:|---:|---:|---|---:|---|
| en_cm_t07 | 45 | 45 | 241.39 | ss/1.080V/125C, conv 3 code 341 trial 5 | 0 / 0 | 0.0727 / 0.0091 |
| en_hi_t01 | 45 | 90 | 222.84 | ss/1.080V/125C, conv 0 code 512 trial 3 | 0 / 0 | 0.0417 / 0.0314 |
| en_hi_t02 | 45 | 90 | 222.65 | ss/1.080V/125C, conv 0 code 512 trial 3 | 0 / 0 | 0.0417 / 0.0314 |
| en_hi_t03 | 45 | 90 | 222.84 | ss/1.080V/125C, conv 0 code 512 trial 3 | 0 / 0 | 0.0417 / 0.0314 |
| en_lo_b16 | 45 | 90 | 200.66 | ss/1.080V/-40C, conv 0 code 512 trial 7 | 0 / 0 | 0.0303 / 0.0309 |

0 unmatched intended levels or edge departures.

## Failed, invalid or missing points

None.
