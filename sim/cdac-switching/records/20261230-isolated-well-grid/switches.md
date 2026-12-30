# CDAC switch and drive measurements

Circuit SHA-256 `aa71bf28d152c69505bd1aeaf427d8390f379bce6f00afa06daaef7886e267e1`. Fast clocks 6.25 ns, slow clock 12.5 ns. 30/45 validated slow references.

## ref0

Complete points 15/45. Every complete point covers 666 MOS devices, 82 drive nets and 126 first-trial handovers.

| Group | Pair | Peak (V) | Device | Corner | Over 1.65 V |
|---|---|---:|---|---|---|
| VCM booster | VDS | 1.54237 | XMpx_n_b4v | sf/1.320V/-40C | no |
| VCM booster | VGB | 1.60797 | XMn4_p_t05v | sf/1.320V/-40C | no |
| VCM booster | VGD | 1.53949 | XMpx_n_b4v | sf/1.320V/-40C | no |
| VCM booster | VGS | 1.54751 | XMn7_n_b4v | sf/1.320V/-40C | no |
| VCM switch | VDS | 0.62403 | XMcm_p_b4 | ff/1.320V/-40C | no |
| VCM switch | VGB | 1.60797 | XMcm_p_t05 | sf/1.320V/-40C | no |
| VCM switch | VGD | 1.10797 | XMcm_p_t05 | sf/1.320V/-40C | no |
| VCM switch | VGS | 1.16167 | XMcm_n_t09 | sf/1.320V/-40C | no |
| VREFN switch | VDS | 1.12402 | XMrn_p_b4 | ff/1.320V/-40C | no |
| VREFN switch | VGB | 1.37236 | XMrn_p_b1 | sf/1.320V/-40C | no |
| VREFN switch | VGD | 1.37236 | XMrn_p_b1 | sf/1.320V/-40C | no |
| VREFN switch | VGS | 1.37185 | XMrn_p_b1 | sf/1.320V/-40C | no |
| VREFP switch | VDS | 1.05912 | XMrp_n_t01 | sf/1.080V/-40C | no |
| VREFP switch | VGB | 1.37946 | XMrp_n_b1 | tt/1.320V/125C | no |
| VREFP switch | VGD | 1.07036 | XMrp_n_b1 | fs/1.080V/27C | no |
| VREFP switch | VGS | 1.37956 | XMrp_n_b4 | ff/1.320V/-40C | no |
| clamp booster | VDS | 1.37844 | XMn7_pc | sf/1.320V/-40C | no |
| clamp booster | VGB | 1.59409 | XMn4_nc | sf/1.320V/-40C | no |
| clamp booster | VGD | 1.37818 | XMp3_nc | sf/1.320V/-40C | no |
| clamp booster | VGS | 1.38630 | XMn7_nc | sf/1.320V/-40C | no |
| input booster | VDS | 1.50347 | XMpx_n | sf/1.320V/-40C | no |
| input booster | VGB | 1.37222 | XMn1_p | sf/1.320V/-40C | no |
| input booster | VGD | 1.50695 | XMpx_n | sf/1.320V/-40C | no |
| input booster | VGS | 1.51948 | XMn7_n | sf/1.320V/-40C | no |
| input switch | VDS | 0.68751 | XMin_p_b8 | ss/1.080V/-40C | no |
| input switch | VGB | 1.22073 | XMin_n_t01 | sf/1.320V/-40C | no |
| input switch | VGD | 1.20954 | XMin_n_t01 | ff/1.320V/125C | no |
| input switch | VGS | 1.21481 | XMin_n_b8 | ff/1.320V/125C | no |
| parking NMOS | VDS | 0.68751 | XMpkn_p_b8 | ss/1.080V/-40C | no |
| parking NMOS | VGB | 1.41368 | XMpkn_p_b8 | sf/1.320V/-40C | no |
| parking NMOS | VGD | 1.36802 | XMpkn_n_b16 | sf/1.320V/-40C | no |
| parking NMOS | VGS | 1.37481 | XMpkn_n_b16 | sf/1.320V/-40C | no |
| parking PMOS | VDS | 0.68751 | XMpkp_p_b8 | ss/1.080V/-40C | no |
| parking PMOS | VGB | 1.41792 | XMpkp_p_b1 | ff/1.320V/125C | no |
| parking PMOS | VGD | 1.45634 | XMpkp_n_b4 | sf/1.320V/-40C | no |
| parking PMOS | VGS | 1.50874 | XMpkp_p_b4 | sf/1.320V/-40C | no |
| top-plate clamp | VDS | 0.43872 | XMms_pc | ff/1.320V/-40C | no |
| top-plate clamp | VGB | 1.59409 | XMms_nc | sf/1.320V/-40C | no |
| top-plate clamp | VGD | 1.09409 | XMms_nc | sf/1.320V/-40C | no |
| top-plate clamp | VGS | 1.12212 | XMms_pc | ss/1.320V/125C | no |
| top-plate park | VDS | 0.43872 | XMtpk_p | ff/1.320V/-40C | no |
| top-plate park | VGB | 1.35790 | XMtpk_p | sf/1.320V/-40C | no |
| top-plate park | VGD | 0.85790 | XMtpk_p | sf/1.320V/-40C | no |
| top-plate park | VGS | 1.07888 | XMtpk_n | ss/1.320V/125C | no |

| Timing | Extreme | ps | Plate | Corner |
|---|---|---:|---|---|
| input off to VCM on | min | 19.42 | n dum, conv 1 | ff/1.320V/125C |
| input off to VCM on | max | 649.79 | p b16, conv 1 | ss/1.080V/-40C |
| clamp off to input off | min | 183.29 | p b1, conv 1 | ff/1.320V/-40C |
| clamp off to input off | max | 578.74 | n dum, conv 1 | ss/1.080V/125C |

Most plates with simultaneous paths 0. Largest parking monitor 0. Correct trial gates 15/15.

| Source | Largest magnitude of net charge, first trial to IDLE (pC) | Corner | Code |
|---|---:|---|---:|
| VREFP | 2.614 | ff/1.080V/-40C | 341 |
| VREFN | 2.388 | ff/1.320V/125C | 341 |
| VCM | 10.199 | fs/1.320V/125C | 512 |

Largest signed switched p-well minus VDD isolation tub potential -0.08045 V (XMn8_p, vddr, ff/1.080V/-40C).

Largest signed switched p-well minus channel terminal potential +0.09854 V (XMin_n_t01, bp_n_t01, ss/1.080V/-40C).

Latest first crossing into an intended level 2.290 ns after its clock edge (en_cm_t06, ss/1.080V/125C, conv 3 code 341 trial 5).

Extra excursions cross half the corner supply away from a requested level and return before the next requested change. Width is between interpolated crossings. For each strobe schedule, the residual is the total absolute input-referred error at the first graded strobe in that conversion at or after the departure. The counts give excursions still active at that strobe. Startup has no graded strobe.

| Drive | Corners | Excursions | Longest (ps) | Corner and cycle | Active at a / b | Worst a / b residual (LSB) |
|---|---:|---:|---:|---|---:|---|
| en_cm_t07 | 15 | 15 | 241.46 | ss/1.080V/125C, conv 3 code 341 trial 5 | 0 / 0 | 0.0415 / 0.0066 |
| en_hi_t01 | 15 | 30 | 222.81 | ss/1.080V/125C, conv 0 code 512 trial 3 | 0 / 0 | 0.0343 / 0.0245 |
| en_hi_t02 | 15 | 30 | 222.61 | ss/1.080V/125C, conv 0 code 512 trial 3 | 0 / 0 | 0.0343 / 0.0245 |
| en_hi_t03 | 15 | 30 | 222.81 | ss/1.080V/125C, conv 0 code 512 trial 3 | 0 / 0 | 0.0343 / 0.0245 |
| en_lo_b16 | 15 | 30 | 200.66 | ss/1.080V/-40C, conv 0 code 512 trial 7 | 0 / 0 | 0.0235 / 0.0241 |

0 unmatched intended levels or edge departures.

## drive5

Complete points 36/45. Every complete point covers 666 MOS devices, 82 drive nets and 126 first-trial handovers.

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

Most plates with simultaneous paths 0. Largest parking monitor 0. Correct trial gates 36/36.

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
| en_cm_t07 | 36 | 36 | 241.39 | ss/1.080V/125C, conv 3 code 341 trial 5 | 0 / 0 | 0.0727 / 0.0091 |
| en_hi_t01 | 36 | 72 | 222.84 | ss/1.080V/125C, conv 0 code 512 trial 3 | 0 / 0 | 0.0417 / 0.0314 |
| en_hi_t02 | 36 | 72 | 222.65 | ss/1.080V/125C, conv 0 code 512 trial 3 | 0 / 0 | 0.0417 / 0.0314 |
| en_hi_t03 | 36 | 72 | 222.84 | ss/1.080V/125C, conv 0 code 512 trial 3 | 0 / 0 | 0.0417 / 0.0314 |
| en_lo_b16 | 36 | 72 | 200.66 | ss/1.080V/-40C, conv 0 code 512 trial 7 | 0 / 0 | 0.0303 / 0.0309 |

0 unmatched intended levels or edge departures.

## drive

Complete points 6/45. Every complete point covers 666 MOS devices, 82 drive nets and 126 first-trial handovers.

| Group | Pair | Peak (V) | Device | Corner | Over 1.65 V |
|---|---|---:|---|---|---|
| VCM booster | VDS | 1.53880 | XMpx_n_b4v | sf/1.320V/-40C | no |
| VCM booster | VGB | 1.60768 | XMn4_p_t06v | sf/1.320V/-40C | no |
| VCM booster | VGD | 1.53595 | XMpx_n_b4v | sf/1.320V/-40C | no |
| VCM booster | VGS | 1.54525 | XMn7_n_b4v | sf/1.320V/-40C | no |
| VCM switch | VDS | 0.64273 | XMcm_p_t15 | ff/1.320V/-40C | no |
| VCM switch | VGB | 1.60768 | XMcm_p_t06 | sf/1.320V/-40C | no |
| VCM switch | VGD | 1.10824 | XMcm_n_t10 | sf/1.320V/-40C | no |
| VCM switch | VGS | 1.14949 | XMcm_p_t06 | sf/1.320V/-40C | no |
| VREFN switch | VDS | 1.14367 | XMrn_p_t15 | ff/1.320V/-40C | no |
| VREFN switch | VGB | 1.37237 | XMrn_p_b1 | sf/1.320V/-40C | no |
| VREFN switch | VGD | 1.37230 | XMrn_p_b1 | sf/1.320V/-40C | no |
| VREFN switch | VGS | 1.37245 | XMrn_p_b1 | sf/1.320V/-40C | no |
| VREFP switch | VDS | 1.15774 | XMrp_n_b16 | ff/1.320V/-40C | no |
| VREFP switch | VGB | 1.36869 | XMrp_n_b2 | ss/1.320V/125C | no |
| VREFP switch | VGD | 1.06554 | XMrp_n_b1 | ss/1.080V/-40C | no |
| VREFP switch | VGS | 1.45504 | XMrp_p_b4 | ff/1.320V/-40C | no |
| clamp booster | VDS | 1.37844 | XMn7_pc | sf/1.320V/-40C | no |
| clamp booster | VGB | 1.59404 | XMn4_nc | sf/1.320V/-40C | no |
| clamp booster | VGD | 1.37818 | XMp3_nc | sf/1.320V/-40C | no |
| clamp booster | VGS | 1.38662 | XMn7_nc | sf/1.320V/-40C | no |
| input booster | VDS | 1.50412 | XMpx_n | sf/1.320V/-40C | no |
| input booster | VGB | 1.37217 | XMn1_p | sf/1.320V/-40C | no |
| input booster | VGD | 1.50764 | XMpx_n | sf/1.320V/-40C | no |
| input booster | VGS | 1.52006 | XMn7_n | sf/1.320V/-40C | no |
| input switch | VDS | 0.74230 | XMin_n_b2 | ff/1.320V/-40C | no |
| input switch | VGB | 1.22010 | XMin_n_t01 | sf/1.320V/-40C | no |
| input switch | VGD | 1.21040 | XMin_n_t01 | ff/1.320V/125C | no |
| input switch | VGS | 1.21680 | XMin_n_b4 | ff/1.320V/125C | no |
| parking NMOS | VDS | 0.74230 | XMpkn_n_b2 | ff/1.320V/-40C | no |
| parking NMOS | VGB | 1.41353 | XMpkn_p_b8 | sf/1.320V/-40C | no |
| parking NMOS | VGD | 1.37382 | XMpkn_n_b16 | sf/1.320V/-40C | no |
| parking NMOS | VGS | 1.42610 | XMpkn_p_b16 | sf/1.320V/-40C | no |
| parking PMOS | VDS | 0.74230 | XMpkp_n_b2 | ff/1.320V/-40C | no |
| parking PMOS | VGB | 1.41805 | XMpkp_p_b1 | ff/1.320V/125C | no |
| parking PMOS | VGD | 1.46159 | XMpkp_n_b4 | sf/1.320V/-40C | no |
| parking PMOS | VGS | 1.58361 | XMpkp_p_b8 | sf/1.320V/-40C | no |
| top-plate clamp | VDS | 0.44232 | XMms_pc | ss/1.080V/-40C | no |
| top-plate clamp | VGB | 1.59404 | XMms_nc | sf/1.320V/-40C | no |
| top-plate clamp | VGD | 1.09418 | XMms_nc | sf/1.320V/-40C | no |
| top-plate clamp | VGS | 1.12246 | XMms_pc | ss/1.320V/125C | no |
| top-plate park | VDS | 0.44232 | XMtpk_p | ss/1.080V/-40C | no |
| top-plate park | VGB | 1.35816 | XMtpk_p | sf/1.320V/-40C | no |
| top-plate park | VGD | 0.97020 | XMtpk_p | ff/1.320V/-40C | no |
| top-plate park | VGS | 1.07740 | XMtpk_n | ss/1.320V/125C | no |

| Timing | Extreme | ps | Plate | Corner |
|---|---|---:|---|---|
| input off to VCM on | min | 19.40 | n dum, conv 1 | ff/1.320V/125C |
| input off to VCM on | max | 635.48 | p b16, conv 1 | ss/1.080V/27C |
| clamp off to input off | min | 181.91 | p b1, conv 1 | ff/1.320V/-40C |
| clamp off to input off | max | 538.14 | n dum, conv 1 | ss/1.080V/27C |

Most plates with simultaneous paths 0. Largest parking monitor 0. Correct trial gates 6/6.

| Source | Largest magnitude of net charge, first trial to IDLE (pC) | Corner | Code |
|---|---:|---|---:|
| VREFP | 2.688 | ff/1.320V/-40C | 341 |
| VREFN | 2.318 | ff/1.320V/125C | 341 |
| VCM | 8.855 | ff/1.320V/125C | 512 |

Largest signed switched p-well minus VDD isolation tub potential -0.08048 V (XMn8_p, vddr, ss/1.080V/-40C).

Largest signed switched p-well minus channel terminal potential +0.13385 V (XMin_p_b4, bp_p_b4, ff/1.320V/-40C).

Latest first crossing into an intended level 2.287 ns after its clock edge (en_cm_t06, ss/1.080V/27C, conv 3 code 341 trial 5).

Extra excursions cross half the corner supply away from a requested level and return before the next requested change. Width is between interpolated crossings. For each strobe schedule, the residual is the total absolute input-referred error at the first graded strobe in that conversion at or after the departure. The counts give excursions still active at that strobe. Startup has no graded strobe.

| Drive | Corners | Excursions | Longest (ps) | Corner and cycle | Active at a / b | Worst a / b residual (LSB) |
|---|---:|---:|---:|---|---:|---|
| en_cm_t07 | 6 | 6 | 241.17 | ss/1.080V/-40C, conv 3 code 341 trial 5 | 0 / 0 | 0.1111 / 0.0096 |
| en_hi_t01 | 6 | 12 | 217.74 | ss/1.080V/-40C, conv 0 code 512 trial 3 | 0 / 0 | 0.0508 / 0.0344 |
| en_hi_t02 | 6 | 12 | 217.56 | ss/1.080V/-40C, conv 0 code 512 trial 3 | 0 / 0 | 0.0508 / 0.0344 |
| en_hi_t03 | 6 | 12 | 217.74 | ss/1.080V/-40C, conv 0 code 512 trial 3 | 0 / 0 | 0.0508 / 0.0344 |
| en_lo_b16 | 6 | 12 | 200.67 | ss/1.080V/-40C, conv 0 code 512 trial 7 | 0 / 0 | 0.0324 / 0.0327 |

0 unmatched intended levels or edge departures.

## ref400

Complete points 1/45. Every complete point covers 666 MOS devices, 82 drive nets and 126 first-trial handovers.

| Group | Pair | Peak (V) | Device | Corner | Over 1.65 V |
|---|---|---:|---|---|---|
| VCM booster | VDS | 1.29898 | XMpx_n_b4v | ss/1.080V/-40C | no |
| VCM booster | VGB | 1.40490 | XMn4_n_t01v | ss/1.080V/-40C | no |
| VCM booster | VGD | 1.29820 | XMpx_n_b4v | ss/1.080V/-40C | no |
| VCM booster | VGS | 1.30367 | XMn7_n_b4v | ss/1.080V/-40C | no |
| VCM switch | VDS | 0.62790 | XMcm_p_t15 | ss/1.080V/-40C | no |
| VCM switch | VGB | 1.40490 | XMcm_n_t01 | ss/1.080V/-40C | no |
| VCM switch | VGD | 0.90490 | XMcm_n_t01 | ss/1.080V/-40C | no |
| VCM switch | VGS | 1.12535 | XMcm_p_t15 | ss/1.080V/-40C | no |
| VREFN switch | VDS | 1.24547 | XMrn_p_t15 | ss/1.080V/-40C | no |
| VREFN switch | VGB | 1.14682 | XMrn_p_b2 | ss/1.080V/-40C | no |
| VREFN switch | VGD | 1.14679 | XMrn_p_b2 | ss/1.080V/-40C | no |
| VREFN switch | VGS | 1.14634 | XMrn_p_b2 | ss/1.080V/-40C | no |
| VREFP switch | VDS | 1.33196 | XMrp_n_t15 | ss/1.080V/-40C | no |
| VREFP switch | VGB | 1.14678 | XMrp_n_b1 | ss/1.080V/-40C | no |
| VREFP switch | VGD | 1.08294 | XMrp_p_t04 | ss/1.080V/-40C | no |
| VREFP switch | VGS | 1.16472 | XMrp_n_t15 | ss/1.080V/-40C | no |
| clamp booster | VDS | 1.13392 | XMn7_pc | ss/1.080V/-40C | no |
| clamp booster | VGB | 1.37910 | XMn4_nc | ss/1.080V/-40C | no |
| clamp booster | VGD | 1.13801 | XMn5_pc | ss/1.080V/-40C | no |
| clamp booster | VGS | 1.14339 | XMn7_nc | ss/1.080V/-40C | no |
| input booster | VDS | 1.34944 | XMn6_p | ss/1.080V/-40C | no |
| input booster | VGB | 1.14692 | XMpx_p | ss/1.080V/-40C | no |
| input booster | VGD | 1.24737 | XMpx_n | ss/1.080V/-40C | no |
| input booster | VGS | 1.25711 | XMn7_n | ss/1.080V/-40C | no |
| input switch | VDS | 0.68529 | XMin_p_b8 | ss/1.080V/-40C | no |
| input switch | VGB | 1.00192 | XMin_n_t01 | ss/1.080V/-40C | no |
| input switch | VGD | 1.04858 | XMin_p_t01 | ss/1.080V/-40C | no |
| input switch | VGS | 1.12571 | XMin_p_t08 | ss/1.080V/-40C | no |
| parking NMOS | VDS | 0.68529 | XMpkn_p_b8 | ss/1.080V/-40C | no |
| parking NMOS | VGB | 1.18741 | XMpkn_p_b8 | ss/1.080V/-40C | no |
| parking NMOS | VGD | 1.12571 | XMpkn_n_b4 | ss/1.080V/-40C | no |
| parking NMOS | VGS | 1.18182 | XMpkn_p_b4 | ss/1.080V/-40C | no |
| parking PMOS | VDS | 0.68529 | XMpkp_p_b8 | ss/1.080V/-40C | no |
| parking PMOS | VGB | 1.22496 | XMpkp_p_b1 | ss/1.080V/-40C | no |
| parking PMOS | VGD | 1.28080 | XMpkp_n_b4 | ss/1.080V/-40C | no |
| parking PMOS | VGS | 1.34537 | XMpkp_n_b4 | ss/1.080V/-40C | no |
| top-plate clamp | VDS | 0.43933 | XMms_pc | ss/1.080V/-40C | no |
| top-plate clamp | VGB | 1.37910 | XMms_nc | ss/1.080V/-40C | no |
| top-plate clamp | VGD | 0.87910 | XMms_nc | ss/1.080V/-40C | no |
| top-plate clamp | VGS | 0.94446 | XMms_pc | ss/1.080V/-40C | no |
| top-plate park | VDS | 0.43933 | XMtpk_p | ss/1.080V/-40C | no |
| top-plate park | VGB | 1.12815 | XMtpk_p | ss/1.080V/-40C | no |
| top-plate park | VGD | 0.62815 | XMtpk_p | ss/1.080V/-40C | no |
| top-plate park | VGS | 0.92209 | XMtpk_n | ss/1.080V/-40C | no |

| Timing | Extreme | ps | Plate | Corner |
|---|---|---:|---|---|
| input off to VCM on | min | 276.83 | n dum, conv 1 | ss/1.080V/-40C |
| input off to VCM on | max | 649.79 | p b16, conv 1 | ss/1.080V/-40C |
| clamp off to input off | min | 360.30 | p b1, conv 1 | ss/1.080V/-40C |
| clamp off to input off | max | 509.75 | n dum, conv 1 | ss/1.080V/-40C |

Most plates with simultaneous paths 0. Largest parking monitor 0. Correct trial gates 1/1.

| Source | Largest magnitude of net charge, first trial to IDLE (pC) | Corner | Code |
|---|---:|---|---:|
| VREFP | 2.545 | ss/1.080V/-40C | 341 |
| VREFN | 2.290 | ss/1.080V/-40C | 341 |
| VCM | 7.625 | ss/1.080V/-40C | 512 |

Largest signed switched p-well minus VDD isolation tub potential -0.08046 V (XMn8_p, vddr, ss/1.080V/-40C).

Largest signed switched p-well minus channel terminal potential +0.09901 V (XMin_n_t01, bp_n_t01, ss/1.080V/-40C).

Latest first crossing into an intended level 2.269 ns after its clock edge (en_cm_t06, ss/1.080V/-40C, conv 3 code 341 trial 5).

Extra excursions cross half the corner supply away from a requested level and return before the next requested change. Width is between interpolated crossings. For each strobe schedule, the residual is the total absolute input-referred error at the first graded strobe in that conversion at or after the departure. The counts give excursions still active at that strobe. Startup has no graded strobe.

| Drive | Corners | Excursions | Longest (ps) | Corner and cycle | Active at a / b | Worst a / b residual (LSB) |
|---|---:|---:|---:|---|---:|---|
| en_cm_t07 | 1 | 1 | 241.27 | ss/1.080V/-40C, conv 3 code 341 trial 5 | 0 / 0 | 5.5041 / 3.8214 |
| en_hi_t01 | 1 | 2 | 218.19 | ss/1.080V/-40C, conv 0 code 512 trial 3 | 0 / 0 | 10.1040 / 6.7414 |
| en_hi_t02 | 1 | 2 | 218.02 | ss/1.080V/-40C, conv 0 code 512 trial 3 | 0 / 0 | 10.1040 / 6.7414 |
| en_hi_t03 | 1 | 2 | 218.19 | ss/1.080V/-40C, conv 0 code 512 trial 3 | 0 / 0 | 10.1040 / 6.7414 |
| en_lo_b16 | 1 | 2 | 200.69 | ss/1.080V/-40C, conv 0 code 512 trial 7 | 0 / 0 | 0.0800 / 0.0521 |

0 unmatched intended levels or edge departures.

## ref1000

Complete points 1/45. Every complete point covers 666 MOS devices, 82 drive nets and 126 first-trial handovers.

| Group | Pair | Peak (V) | Device | Corner | Over 1.65 V |
|---|---|---:|---|---|---|
| VCM booster | VDS | 1.29898 | XMpx_n_b4v | ss/1.080V/-40C | no |
| VCM booster | VGB | 1.40490 | XMn4_n_t01v | ss/1.080V/-40C | no |
| VCM booster | VGD | 1.29820 | XMpx_n_b4v | ss/1.080V/-40C | no |
| VCM booster | VGS | 1.30367 | XMn7_n_b4v | ss/1.080V/-40C | no |
| VCM switch | VDS | 0.62907 | XMcm_p_t15 | ss/1.080V/-40C | no |
| VCM switch | VGB | 1.40490 | XMcm_n_t01 | ss/1.080V/-40C | no |
| VCM switch | VGD | 0.90490 | XMcm_n_t01 | ss/1.080V/-40C | no |
| VCM switch | VGS | 1.12623 | XMcm_p_t15 | ss/1.080V/-40C | no |
| VREFN switch | VDS | 1.30946 | XMrn_p_t15 | ss/1.080V/-40C | no |
| VREFN switch | VGB | 1.14682 | XMrn_p_b2 | ss/1.080V/-40C | no |
| VREFN switch | VGD | 1.14670 | XMrn_p_b2 | ss/1.080V/-40C | no |
| VREFN switch | VGS | 1.14625 | XMrn_p_b2 | ss/1.080V/-40C | no |
| VREFP switch | VDS | 1.37180 | XMrp_n_t15 | ss/1.080V/-40C | no |
| VREFP switch | VGB | 1.14675 | XMrp_n_b1 | ss/1.080V/-40C | no |
| VREFP switch | VGD | 1.06543 | XMrp_n_b1 | ss/1.080V/-40C | no |
| VREFP switch | VGS | 1.16700 | XMrp_n_t15 | ss/1.080V/-40C | no |
| clamp booster | VDS | 1.13392 | XMn7_pc | ss/1.080V/-40C | no |
| clamp booster | VGB | 1.37910 | XMn4_nc | ss/1.080V/-40C | no |
| clamp booster | VGD | 1.13801 | XMn5_pc | ss/1.080V/-40C | no |
| clamp booster | VGS | 1.14339 | XMn7_nc | ss/1.080V/-40C | no |
| input booster | VDS | 1.34944 | XMn6_p | ss/1.080V/-40C | no |
| input booster | VGB | 1.14692 | XMpx_p | ss/1.080V/-40C | no |
| input booster | VGD | 1.24737 | XMpx_n | ss/1.080V/-40C | no |
| input booster | VGS | 1.25711 | XMn7_n | ss/1.080V/-40C | no |
| input switch | VDS | 0.68466 | XMin_p_b8 | ss/1.080V/-40C | no |
| input switch | VGB | 1.00192 | XMin_n_t01 | ss/1.080V/-40C | no |
| input switch | VGD | 1.05014 | XMin_p_t01 | ss/1.080V/-40C | no |
| input switch | VGS | 1.12579 | XMin_p_t08 | ss/1.080V/-40C | no |
| parking NMOS | VDS | 0.68466 | XMpkn_p_b8 | ss/1.080V/-40C | no |
| parking NMOS | VGB | 1.18741 | XMpkn_p_b8 | ss/1.080V/-40C | no |
| parking NMOS | VGD | 1.13073 | XMpkn_n_b2 | ss/1.080V/-40C | no |
| parking NMOS | VGS | 1.21435 | XMpkn_p_b4 | ss/1.080V/-40C | no |
| parking PMOS | VDS | 0.68466 | XMpkp_p_b8 | ss/1.080V/-40C | no |
| parking PMOS | VGB | 1.22496 | XMpkp_p_b1 | ss/1.080V/-40C | no |
| parking PMOS | VGD | 1.27886 | XMpkp_n_b2 | ss/1.080V/-40C | no |
| parking PMOS | VGS | 1.34128 | XMpkp_n_b2 | ss/1.080V/-40C | no |
| top-plate clamp | VDS | 0.44142 | XMms_pc | ss/1.080V/-40C | no |
| top-plate clamp | VGB | 1.37910 | XMms_nc | ss/1.080V/-40C | no |
| top-plate clamp | VGD | 0.87910 | XMms_nc | ss/1.080V/-40C | no |
| top-plate clamp | VGS | 0.94446 | XMms_pc | ss/1.080V/-40C | no |
| top-plate park | VDS | 0.44142 | XMtpk_p | ss/1.080V/-40C | no |
| top-plate park | VGB | 1.12815 | XMtpk_p | ss/1.080V/-40C | no |
| top-plate park | VGD | 0.62815 | XMtpk_p | ss/1.080V/-40C | no |
| top-plate park | VGS | 0.92209 | XMtpk_n | ss/1.080V/-40C | no |

| Timing | Extreme | ps | Plate | Corner |
|---|---|---:|---|---|
| input off to VCM on | min | 276.83 | n dum, conv 1 | ss/1.080V/-40C |
| input off to VCM on | max | 649.79 | p b16, conv 1 | ss/1.080V/-40C |
| clamp off to input off | min | 360.30 | p b1, conv 1 | ss/1.080V/-40C |
| clamp off to input off | max | 509.75 | n dum, conv 1 | ss/1.080V/-40C |

Most plates with simultaneous paths 0. Largest parking monitor 0. Correct trial gates 1/1.

| Source | Largest magnitude of net charge, first trial to IDLE (pC) | Corner | Code |
|---|---:|---|---:|
| VREFP | 2.426 | ss/1.080V/-40C | 341 |
| VREFN | 2.203 | ss/1.080V/-40C | 341 |
| VCM | 7.648 | ss/1.080V/-40C | 512 |

Largest signed switched p-well minus VDD isolation tub potential -0.08046 V (XMn8_p, vddr, ss/1.080V/-40C).

Largest signed switched p-well minus channel terminal potential +0.09905 V (XMin_n_t01, bp_n_t01, ss/1.080V/-40C).

Latest first crossing into an intended level 2.267 ns after its clock edge (en_cm_t06, ss/1.080V/-40C, conv 3 code 341 trial 5).

Extra excursions cross half the corner supply away from a requested level and return before the next requested change. Width is between interpolated crossings. For each strobe schedule, the residual is the total absolute input-referred error at the first graded strobe in that conversion at or after the departure. The counts give excursions still active at that strobe. Startup has no graded strobe.

| Drive | Corners | Excursions | Longest (ps) | Corner and cycle | Active at a / b | Worst a / b residual (LSB) |
|---|---:|---:|---:|---|---:|---|
| en_cm_t07 | 1 | 1 | 241.31 | ss/1.080V/-40C, conv 3 code 341 trial 5 | 0 / 0 | 10.2661 / 8.8145 |
| en_hi_t01 | 1 | 2 | 218.79 | ss/1.080V/-40C, conv 0 code 512 trial 3 | 0 / 0 | 23.6816 / 19.9812 |
| en_hi_t02 | 1 | 2 | 218.61 | ss/1.080V/-40C, conv 0 code 512 trial 3 | 0 / 0 | 23.6816 / 19.9812 |
| en_hi_t03 | 1 | 2 | 218.79 | ss/1.080V/-40C, conv 0 code 512 trial 3 | 0 / 0 | 23.6816 / 19.9812 |
| en_lo_b16 | 1 | 2 | 200.69 | ss/1.080V/-40C, conv 0 code 512 trial 7 | 0 / 0 | 0.3162 / 0.2447 |

0 unmatched intended levels or edge departures.

## vcm50

Complete points 1/45. Every complete point covers 666 MOS devices, 82 drive nets and 126 first-trial handovers.

| Group | Pair | Peak (V) | Device | Corner | Over 1.65 V |
|---|---|---:|---|---|---|
| VCM booster | VDS | 1.51684 | XMpx_n_b4v | ff/1.320V/-40C | no |
| VCM booster | VGB | 1.59782 | XMn4_n_t15v | ff/1.320V/-40C | no |
| VCM booster | VGD | 1.51086 | XMpx_n_b4v | ff/1.320V/-40C | no |
| VCM booster | VGS | 1.52093 | XMn7_n_b4v | ff/1.320V/-40C | no |
| VCM switch | VDS | 0.74430 | XMcm_p_b16 | ff/1.320V/-40C | no |
| VCM switch | VGB | 1.59782 | XMcm_n_t15 | ff/1.320V/-40C | no |
| VCM switch | VGD | 1.18924 | XMcm_n_dum | ff/1.320V/-40C | no |
| VCM switch | VGS | 1.17349 | XMcm_p_dum | ff/1.320V/-40C | no |
| VREFN switch | VDS | 1.12422 | XMrn_p_b4 | ff/1.320V/-40C | no |
| VREFN switch | VGB | 1.36553 | XMrn_p_b2 | ff/1.320V/-40C | no |
| VREFN switch | VGD | 1.36553 | XMrn_p_b2 | ff/1.320V/-40C | no |
| VREFN switch | VGS | 1.36780 | XMrn_p_b2 | ff/1.320V/-40C | no |
| VREFP switch | VDS | 1.28821 | XMrp_p_b4 | ff/1.320V/-40C | no |
| VREFP switch | VGB | 1.36997 | XMrp_n_b16 | ff/1.320V/-40C | no |
| VREFP switch | VGD | 1.04997 | XMrp_n_b16 | ff/1.320V/-40C | no |
| VREFP switch | VGS | 1.60879 | XMrp_p_b4 | ff/1.320V/-40C | no |
| clamp booster | VDS | 1.37052 | XMp3_nc | ff/1.320V/-40C | no |
| clamp booster | VGB | 1.58931 | XMn4_nc | ff/1.320V/-40C | no |
| clamp booster | VGD | 1.38554 | XMn6_pc | ff/1.320V/-40C | no |
| clamp booster | VGS | 1.38554 | XMp2_pc | ff/1.320V/-40C | no |
| input booster | VDS | 1.48727 | XMpx_n | ff/1.320V/-40C | no |
| input booster | VGB | 1.36215 | XMpx_p | ff/1.320V/-40C | no |
| input booster | VGD | 1.48800 | XMpx_n | ff/1.320V/-40C | no |
| input booster | VGS | 1.51083 | XMn7_n | ff/1.320V/-40C | no |
| input switch | VDS | 0.86280 | XMin_n_b2 | ff/1.320V/-40C | no |
| input switch | VGB | 1.21737 | XMin_n_t01 | ff/1.320V/-40C | no |
| input switch | VGD | 1.19218 | XMin_n_t01 | ff/1.320V/-40C | no |
| input switch | VGS | 1.20157 | XMin_n_b8 | ff/1.320V/-40C | no |
| parking NMOS | VDS | 0.86280 | XMpkn_n_b2 | ff/1.320V/-40C | no |
| parking NMOS | VGB | 1.38760 | XMpkn_p_dum | ff/1.320V/-40C | no |
| parking NMOS | VGD | 1.36414 | XMpkn_n_b16 | ff/1.320V/-40C | no |
| parking NMOS | VGS | 1.53890 | XMpkn_p_b8 | ff/1.320V/-40C | no |
| parking PMOS | VDS | 0.86280 | XMpkp_n_b2 | ff/1.320V/-40C | no |
| parking PMOS | VGB | 1.40459 | XMpkp_p_b1 | ff/1.320V/-40C | no |
| parking PMOS | VGD | 1.43726 | XMpkp_n_dum | ff/1.320V/-40C | no |
| parking PMOS | VGS | 1.70795 | XMpkp_p_b2 | ff/1.320V/-40C | yes |
| top-plate clamp | VDS | 0.46054 | XMms_nc | ff/1.320V/-40C | no |
| top-plate clamp | VGB | 1.58931 | XMms_nc | ff/1.320V/-40C | no |
| top-plate clamp | VGD | 1.08643 | XMms_nc | ff/1.320V/-40C | no |
| top-plate clamp | VGS | 1.10937 | XMms_pc | ff/1.320V/-40C | no |
| top-plate park | VDS | 0.46054 | XMtpk_n | ff/1.320V/-40C | no |
| top-plate park | VGB | 1.34970 | XMtpk_p | ff/1.320V/-40C | no |
| top-plate park | VGD | 1.16369 | XMtpk_p | ff/1.320V/-40C | no |
| top-plate park | VGS | 1.09911 | XMtpk_n | ff/1.320V/-40C | no |

| Timing | Extreme | ps | Plate | Corner |
|---|---|---:|---|---|
| input off to VCM on | min | 50.82 | n dum, conv 1 | ff/1.320V/-40C |
| input off to VCM on | max | 206.53 | p t15, conv 1 | ff/1.320V/-40C |
| clamp off to input off | min | 175.94 | p b1, conv 1 | ff/1.320V/-40C |
| clamp off to input off | max | 256.83 | n b8, conv 1 | ff/1.320V/-40C |

Most plates with simultaneous paths 34. Largest parking monitor 0. Correct trial gates 1/1.

| Source | Largest magnitude of net charge, first trial to IDLE (pC) | Corner | Code |
|---|---:|---|---:|
| VREFP | 2.786 | ff/1.320V/-40C | 1023 |
| VREFN | 2.049 | ff/1.320V/-40C | 341 |
| VCM | 6.187 | ff/1.320V/-40C | 341 |

Points outside a switch-voltage, conduction or timing requirement.

| Corner | Peak pair (V) | Overlap | Parking | Trial gate correct | Minimum gap (ps) | Minimum clamp separation (ps) |
|---|---:|---:|---:|---|---:|---:|
| ff/1.320V/-40C | 1.70795 | 34 | 0 | True | 50.82 | 175.94 |

Largest signed switched p-well minus VDD isolation tub potential -0.32050 V (XMn8_p, vddr, ff/1.320V/-40C).

Largest signed switched p-well minus channel terminal potential +0.28838 V (XMin_p_b4, bp_p_b4, ff/1.320V/-40C).

Latest first crossing into an intended level 1.159 ns after its clock edge (en_cm_t06, ff/1.320V/-40C, conv 3 code 341 trial 5).

Extra excursions cross half the corner supply away from a requested level and return before the next requested change. Width is between interpolated crossings. For each strobe schedule, the residual is the total absolute input-referred error at the first graded strobe in that conversion at or after the departure. The counts give excursions still active at that strobe. Startup has no graded strobe.

| Drive | Corners | Excursions | Longest (ps) | Corner and cycle | Active at a / b | Worst a / b residual (LSB) |
|---|---:|---:|---:|---|---:|---|
| en_cm_t07 | 1 | 1 | 103.23 | ff/1.320V/-40C, conv 3 code 341 trial 5 | 0 / 0 | 0.0518 / 0.0502 |
| en_hi_t01 | 1 | 2 | 110.96 | ff/1.320V/-40C, conv 0 code 512 trial 3 | 0 / 0 | 0.1495 / 0.1523 |
| en_hi_t02 | 1 | 2 | 110.92 | ff/1.320V/-40C, conv 0 code 512 trial 3 | 0 / 0 | 0.1495 / 0.1523 |
| en_hi_t03 | 1 | 2 | 110.96 | ff/1.320V/-40C, conv 0 code 512 trial 3 | 0 / 0 | 0.1495 / 0.1523 |
| en_lo_b16 | 1 | 2 | 92.83 | ff/1.320V/-40C, conv 2 code 512 trial 7 | 0 / 0 | 0.1526 / 0.1521 |

0 unmatched intended levels or edge departures.

## Failed, invalid or missing points

- slow: 15 missing points: tt/1.200V/-40C, tt/1.200V/125C, tt/1.320V/27C, ff/1.200V/-40C, ff/1.200V/27C, ff/1.200V/125C, ss/1.200V/-40C, ss/1.200V/27C, ss/1.200V/125C, fs/1.200V/-40C, fs/1.200V/27C, fs/1.200V/125C, sf/1.200V/-40C, sf/1.200V/27C, sf/1.200V/125C
- ref0: 30 missing points: tt/1.080V/-40C, tt/1.080V/125C, tt/1.200V/-40C, tt/1.200V/125C, tt/1.320V/-40C, tt/1.320V/27C, ff/1.080V/27C, ff/1.080V/125C, ff/1.200V/-40C, ff/1.200V/27C, ff/1.200V/125C, ff/1.320V/27C, ss/1.200V/-40C, ss/1.200V/27C, ss/1.200V/125C, ss/1.320V/-40C, ss/1.320V/27C, fs/1.080V/-40C, fs/1.080V/125C, fs/1.200V/-40C, fs/1.200V/27C, fs/1.200V/125C, fs/1.320V/-40C, fs/1.320V/27C, sf/1.080V/27C, sf/1.080V/125C, sf/1.200V/-40C, sf/1.200V/27C, sf/1.200V/125C, sf/1.320V/27C
- drive5: 9 missing points: tt/1.200V/125C, ff/1.200V/27C, ff/1.200V/125C, ss/1.200V/27C, ss/1.200V/125C, fs/1.200V/27C, fs/1.200V/125C, sf/1.200V/27C, sf/1.200V/125C
- drive: 39 missing points: tt/1.080V/-40C, tt/1.080V/27C, tt/1.080V/125C, tt/1.200V/-40C, tt/1.200V/27C, tt/1.200V/125C, tt/1.320V/-40C, tt/1.320V/27C, tt/1.320V/125C, ff/1.080V/-40C, ff/1.080V/27C, ff/1.080V/125C, ff/1.200V/-40C, ff/1.200V/27C, ff/1.200V/125C, ff/1.320V/27C, ss/1.080V/125C, ss/1.200V/-40C, ss/1.200V/27C, ss/1.200V/125C, ss/1.320V/-40C, ss/1.320V/27C, fs/1.080V/-40C, fs/1.080V/27C, fs/1.080V/125C, fs/1.200V/-40C, fs/1.200V/27C, fs/1.200V/125C, fs/1.320V/-40C, fs/1.320V/27C, fs/1.320V/125C, sf/1.080V/-40C, sf/1.080V/27C, sf/1.080V/125C, sf/1.200V/-40C, sf/1.200V/27C, sf/1.200V/125C, sf/1.320V/27C, sf/1.320V/125C
- ref400: 44 missing points: tt/1.080V/-40C, tt/1.080V/27C, tt/1.080V/125C, tt/1.200V/-40C, tt/1.200V/27C, tt/1.200V/125C, tt/1.320V/-40C, tt/1.320V/27C, tt/1.320V/125C, ff/1.080V/-40C, ff/1.080V/27C, ff/1.080V/125C, ff/1.200V/-40C, ff/1.200V/27C, ff/1.200V/125C, ff/1.320V/-40C, ff/1.320V/27C, ff/1.320V/125C, ss/1.080V/27C, ss/1.080V/125C, ss/1.200V/-40C, ss/1.200V/27C, ss/1.200V/125C, ss/1.320V/-40C, ss/1.320V/27C, ss/1.320V/125C, fs/1.080V/-40C, fs/1.080V/27C, fs/1.080V/125C, fs/1.200V/-40C, fs/1.200V/27C, fs/1.200V/125C, fs/1.320V/-40C, fs/1.320V/27C, fs/1.320V/125C, sf/1.080V/-40C, sf/1.080V/27C, sf/1.080V/125C, sf/1.200V/-40C, sf/1.200V/27C, sf/1.200V/125C, sf/1.320V/-40C, sf/1.320V/27C, sf/1.320V/125C
- ref1000: 44 missing points: tt/1.080V/-40C, tt/1.080V/27C, tt/1.080V/125C, tt/1.200V/-40C, tt/1.200V/27C, tt/1.200V/125C, tt/1.320V/-40C, tt/1.320V/27C, tt/1.320V/125C, ff/1.080V/-40C, ff/1.080V/27C, ff/1.080V/125C, ff/1.200V/-40C, ff/1.200V/27C, ff/1.200V/125C, ff/1.320V/-40C, ff/1.320V/27C, ff/1.320V/125C, ss/1.080V/27C, ss/1.080V/125C, ss/1.200V/-40C, ss/1.200V/27C, ss/1.200V/125C, ss/1.320V/-40C, ss/1.320V/27C, ss/1.320V/125C, fs/1.080V/-40C, fs/1.080V/27C, fs/1.080V/125C, fs/1.200V/-40C, fs/1.200V/27C, fs/1.200V/125C, fs/1.320V/-40C, fs/1.320V/27C, fs/1.320V/125C, sf/1.080V/-40C, sf/1.080V/27C, sf/1.080V/125C, sf/1.200V/-40C, sf/1.200V/27C, sf/1.200V/125C, sf/1.320V/-40C, sf/1.320V/27C, sf/1.320V/125C
- vcm50: 44 missing points: tt/1.080V/-40C, tt/1.080V/27C, tt/1.080V/125C, tt/1.200V/-40C, tt/1.200V/27C, tt/1.200V/125C, tt/1.320V/-40C, tt/1.320V/27C, tt/1.320V/125C, ff/1.080V/-40C, ff/1.080V/27C, ff/1.080V/125C, ff/1.200V/-40C, ff/1.200V/27C, ff/1.200V/125C, ff/1.320V/27C, ff/1.320V/125C, ss/1.080V/-40C, ss/1.080V/27C, ss/1.080V/125C, ss/1.200V/-40C, ss/1.200V/27C, ss/1.200V/125C, ss/1.320V/-40C, ss/1.320V/27C, ss/1.320V/125C, fs/1.080V/-40C, fs/1.080V/27C, fs/1.080V/125C, fs/1.200V/-40C, fs/1.200V/27C, fs/1.200V/125C, fs/1.320V/-40C, fs/1.320V/27C, fs/1.320V/125C, sf/1.080V/-40C, sf/1.080V/27C, sf/1.080V/125C, sf/1.200V/-40C, sf/1.200V/27C, sf/1.200V/125C, sf/1.320V/-40C, sf/1.320V/27C, sf/1.320V/125C
