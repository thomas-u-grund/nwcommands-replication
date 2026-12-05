# Part 2: nwalaam 1.4.2 vs ALAAMEE (23b80aa)

## Time and convergence

| model | program | n ok/seeds | converged | median s | ratio ALAAMEE/nwalaam |
|---|---|---|---|---|---|
| K1 | ALAAMEE-SA | 1/5 | 1/5 | 13.5 |  |
| K1 | nwalaam-SA | 5/5 | 5/5 | 0.303 | 44.6 |
| K1 | ALAAMEE-EE10 | 5/5 | 50/50 | 2.38e+03 |  |
| K1 | nwalaam-EE10 | 5/5 | 5/5 | 13.6 | 175.5 |
| K1 | nwalaam-EE30 | 5/5 | 5/5 | 40.6 | 58.6 |
| L1 | ALAAMEE-SA | 5/5 | 5/5 | 79.4 |  |
| L1 | nwalaam-SA | 5/5 | 5/5 | 2.34 | 34.0 |
| L1 | ALAAMEE-EE10 | 5/5 | 50/50 | 3.02e+03 |  |
| L1 | nwalaam-EE10 | 5/5 | 5/5 | 26.6 | 113.5 |
| L1 | nwalaam-EE30 | 5/5 | 5/5 | 79.9 | 37.7 |
| G1 | ALAAMEE-SA | 5/5 | 5/5 | 14.5 |  |
| G1 | nwalaam-SA | 5/5 | 5/5 | 0.419 | 34.7 |
| G1 | ALAAMEE-EE10 | 5/5 | 50/50 | 2.6e+03 |  |
| G1 | nwalaam-EE10 | 5/5 | 5/5 | 19.9 | 130.3 |
| G1 | nwalaam-EE30 | 5/5 | 5/5 | 59.7 | 43.4 |
| S50 | ALAAMEE-SA | 5/5 | 5/5 | 8.94 |  |
| S50 | nwalaam-SA | 5/5 | 5/5 | 0.727 | 12.3 |
| S50 | ALAAMEE-EE10 | 5/5 | 50/50 | 3.08e+03 |  |
| S50 | nwalaam-EE10 | 5/5 | 5/5 | 32.4 | 95.0 |
| S50 | nwalaam-EE30 | 5/5 | 5/5 | 97.2 | 31.6 |
| S100 | ALAAMEE-SA | 5/5 | 5/5 | 45.1 |  |
| S100 | nwalaam-SA | 5/5 | 5/5 | 0.71 | 63.5 |
| S100 | ALAAMEE-EE10 | 5/5 | 50/50 | 3.14e+03 |  |
| S100 | nwalaam-EE10 | 5/5 | 5/5 | 34.4 | 91.3 |
| S100 | nwalaam-EE30 | 5/5 | 5/5 | 103 | 30.4 |
| S200 | ALAAMEE-SA | 5/5 | 5/5 | 61.1 |  |
| S200 | nwalaam-SA | 5/5 | 5/5 | 0.799 | 76.4 |
| S200 | ALAAMEE-EE10 | 5/5 | 50/50 | 3.15e+03 |  |
| S200 | nwalaam-EE10 | 5/5 | 5/5 | 38.8 | 81.3 |
| S200 | nwalaam-EE30 | 5/5 | 5/5 | 117 | 27.1 |
| S500 | ALAAMEE-SA | 5/5 | 5/5 | 153 |  |
| S500 | nwalaam-SA | 5/5 | 5/5 | 0.822 | 186.4 |
| S500 | ALAAMEE-EE10 | 5/5 | 50/50 | 3.23e+03 |  |
| S500 | nwalaam-EE10 | 5/5 | 5/5 | 39.4 | 82.0 |
| S500 | nwalaam-EE30 | 5/5 | 5/5 | 118 | 27.3 |

## Agreement of the mean estimates (5 seeds)

| model | comparison | max over coefficients of |mean nwalaam - mean ALAAMEE| / mean ALAAMEE SE | at coefficient | seed spread (SD of estimate over seeds), nwalaam / ALAAMEE, at that coefficient |
|---|---|---|---|---|
| K1 | nwalaam-SA vs ALAAMEE-SA | 0.126 | activity | 0.00191 / nan |
| K1 | nwalaam-EE10 vs ALAAMEE-EE10 | 0.002 | contagion | 0.00781 / 0.00344 |
| K1 | nwalaam-EE30 vs ALAAMEE-EE10 | 0.002 | contagion | 0.00372 / 0.00344 |
| L1 | nwalaam-SA vs ALAAMEE-SA | 0.057 | receiver | 0.00113 / 0.00597 |
| L1 | nwalaam-EE10 vs ALAAMEE-EE10 | 0.279 | contagion | 0.0485 / 0.0114 |
| L1 | nwalaam-EE30 vs ALAAMEE-EE10 | 0.280 | contagion | 0.0483 / 0.0114 |
| G1 | nwalaam-SA vs ALAAMEE-SA | 0.108 | ego(alc_c) | 0.00392 / 0.0671 |
| G1 | nwalaam-EE10 vs ALAAMEE-EE10 | 0.000 | sender | 0.000705 / 0.00191 |
| G1 | nwalaam-EE30 vs ALAAMEE-EE10 | 0.000 | sender | 0.00124 / 0.00191 |
| S50 | nwalaam-SA vs ALAAMEE-SA | 0.059 | density | 0.0878 / 0.728 |
| S50 | nwalaam-EE10 vs ALAAMEE-EE10 | 0.001 | triangle1 | 0.00126 / 0.00205 |
| S50 | nwalaam-EE30 vs ALAAMEE-EE10 | 0.001 | density | 0.011 / 0.0168 |
| S100 | nwalaam-SA vs ALAAMEE-SA | 0.032 | triangle1 | 0.00233 / 0.00432 |
| S100 | nwalaam-EE10 vs ALAAMEE-EE10 | 0.000 | triangle1 | 0.000539 / 0.000391 |
| S100 | nwalaam-EE30 vs ALAAMEE-EE10 | 0.000 | triangle1 | 0.000581 / 0.000391 |
| S200 | nwalaam-SA vs ALAAMEE-SA | 0.074 | ego(x) | 0.0071 / 0.0242 |
| S200 | nwalaam-EE10 vs ALAAMEE-EE10 | 0.001 | activity | 0.00357 / 0.00193 |
| S200 | nwalaam-EE30 vs ALAAMEE-EE10 | 0.001 | triangle1 | 0.000403 / 0.00061 |
| S500 | nwalaam-SA vs ALAAMEE-SA | 0.041 | activity | 0.00344 / 0.00626 |
| S500 | nwalaam-EE10 vs ALAAMEE-EE10 | 0.001 | activity | 0.000577 / 0.00116 |
| S500 | nwalaam-EE30 vs ALAAMEE-EE10 | 0.002 | activity | 0.000755 / 0.00116 |

## Per coefficient (mean over seeds; SE = mean of the standard errors)

### K1 (density, activity, contagion)

| effect | ALAAMEE-SA | nwalaam-SA | ALAAMEE-EE10 | nwalaam-EE10 | nwalaam-EE30 | exact ML |
|---|---|---|---|---|---|---|
| density | 0.644 (se 0.991; sd nan) | 0.534 (se 0.946; sd 0.011) | -0.042 (se 6.855; sd 0.001) | -0.044 (se 1.002; sd 0.004) | -0.044 (se 1.025; sd 0.004) | 0.535 (se 0.941) |
| activity | -0.878 (se 0.316; sd nan) | -0.838 (se 0.298; sd 0.002) | -0.739 (se 1.738; sd 0.002) | -0.741 (se 0.258; sd 0.004) | -0.741 (se 0.261; sd 0.002) | -0.832 (se 0.295) |
| contagion | 1.493 (se 0.429; sd nan) | 1.474 (se 0.401; sd 0.007) | 1.517 (se 2.352; sd 0.003) | 1.521 (se 0.381; sd 0.008) | 1.522 (se 0.373; sd 0.004) | 1.461 (se 0.394) |

### L1 (density, contagion, sender, receiver, ego(age_c))

| effect | ALAAMEE-SA | nwalaam-SA | ALAAMEE-EE10 | nwalaam-EE10 | nwalaam-EE30 |
|---|---|---|---|---|---|
| density | -0.666 (se 0.830; sd 0.024) | -0.680 (se 0.839; sd 0.010) | -0.467 (se 7.318; sd 0.075) | -0.533 (se 1.099; sd 0.322) | -0.529 (se 1.072; sd 0.318) |
| contagion | 0.304 (se 0.043; sd 0.001) | 0.304 (se 0.043; sd 0.001) | 0.478 (se 0.188; sd 0.011) | 0.426 (se 0.033; sd 0.049) | 0.425 (se 0.032; sd 0.048) |
| sender | -0.198 (se 0.079; sd 0.005) | -0.201 (se 0.079; sd 0.002) | -0.321 (se 0.684; sd 0.025) | -0.281 (se 0.108; sd 0.051) | -0.281 (se 0.109; sd 0.050) |
| receiver | -0.027 (se 0.089; sd 0.006) | -0.022 (se 0.090; sd 0.001) | -0.069 (se 0.873; sd 0.018) | -0.069 (se 0.136; sd 0.063) | -0.069 (se 0.132; sd 0.062) |
| ego(age_c) | -0.031 (se 0.028; sd 0.002) | -0.031 (se 0.028; sd 0.001) | -0.071 (se 0.249; sd 0.006) | -0.060 (se 0.036; sd 0.013) | -0.060 (se 0.037; sd 0.013) |

### G1 (density, contagion, sender, receiver, ego(alc_c))

| effect | ALAAMEE-SA | nwalaam-SA | ALAAMEE-EE10 | nwalaam-EE10 | nwalaam-EE30 |
|---|---|---|---|---|---|
| density | -1.163 (se 1.029; sd 0.050) | -1.209 (se 1.047; sd 0.021) | -1.213 (se 8.141; sd 0.002) | -1.209 (se 1.231; sd 0.001) | -1.211 (se 1.181; sd 0.001) |
| contagion | 0.409 (se 0.327; sd 0.009) | 0.396 (se 0.332; sd 0.007) | 0.440 (se 2.538; sd 0.001) | 0.440 (se 0.388; sd 0.001) | 0.440 (se 0.385; sd 0.001) |
| sender | -0.383 (se 0.554; sd 0.016) | -0.363 (se 0.561; sd 0.011) | -0.316 (se 4.277; sd 0.002) | -0.318 (se 0.633; sd 0.001) | -0.317 (se 0.627; sd 0.001) |
| receiver | -0.249 (se 0.379; sd 0.016) | -0.266 (se 0.387; sd 0.006) | -0.303 (se 2.967; sd 0.001) | -0.302 (se 0.441; sd 0.001) | -0.302 (se 0.450; sd 0.000) |
| ego(alc_c) | 1.790 (se 0.680; sd 0.067) | 1.864 (se 0.702; sd 0.004) | 1.760 (se 5.280; sd 0.001) | 1.760 (se 0.766; sd 0.002) | 1.760 (se 0.790; sd 0.001) |

### S50 (density, activity, contagion, triangle1, ego(x))

| effect | ALAAMEE-SA | nwalaam-SA | ALAAMEE-EE10 | nwalaam-EE10 | nwalaam-EE30 |
|---|---|---|---|---|---|
| density | -6.890 (se 3.375; sd 0.728) | -7.089 (se 3.410; sd 0.088) | -2.922 (se 21.072; sd 0.017) | -2.910 (se 3.213; sd 0.006) | -2.909 (se 3.117; sd 0.011) |
| activity | 0.584 (se 0.580; sd 0.116) | 0.603 (se 0.584; sd 0.013) | -0.050 (se 4.761; sd 0.001) | -0.051 (se 0.708; sd 0.001) | -0.051 (se 0.689; sd 0.001) |
| contagion | 0.915 (se 0.197; sd 0.024) | 0.923 (se 0.200; sd 0.004) | 0.998 (se 1.070; sd 0.000) | 0.998 (se 0.161; sd 0.001) | 0.998 (se 0.159; sd 0.001) |
| triangle1 | 0.088 (se 0.186; sd 0.004) | 0.097 (se 0.186; sd 0.003) | 0.036 (se 1.370; sd 0.002) | 0.035 (se 0.204; sd 0.001) | 0.035 (se 0.204; sd 0.001) |
| ego(x) | -0.048 (se 0.675; sd 0.075) | -0.072 (se 0.674; sd 0.008) | -0.071 (se 5.519; sd 0.003) | -0.071 (se 0.850; sd 0.002) | -0.071 (se 0.823; sd 0.001) |

### S100 (density, activity, contagion, triangle1, ego(x))

| effect | ALAAMEE-SA | nwalaam-SA | ALAAMEE-EE10 | nwalaam-EE10 | nwalaam-EE30 |
|---|---|---|---|---|---|
| density | -0.830 (se 1.801; sd 0.043) | -0.812 (se 1.781; sd 0.013) | -0.752 (se 13.194; sd 0.005) | -0.749 (se 1.930; sd 0.008) | -0.751 (se 1.935; sd 0.003) |
| activity | -0.098 (se 0.392; sd 0.017) | -0.103 (se 0.387; sd 0.004) | -0.094 (se 2.982; sd 0.001) | -0.094 (se 0.443; sd 0.002) | -0.094 (se 0.442; sd 0.001) |
| contagion | 0.218 (se 0.296; sd 0.012) | 0.214 (se 0.288; sd 0.003) | 0.215 (se 1.711; sd 0.001) | 0.215 (se 0.265; sd 0.001) | 0.215 (se 0.264; sd 0.000) |
| triangle1 | 0.194 (se 0.134; sd 0.004) | 0.198 (se 0.134; sd 0.002) | 0.181 (se 1.006; sd 0.000) | 0.181 (se 0.149; sd 0.001) | 0.181 (se 0.149; sd 0.001) |
| ego(x) | 0.876 (se 0.509; sd 0.018) | 0.877 (se 0.508; sd 0.009) | 0.841 (se 3.939; sd 0.001) | 0.841 (se 0.586; sd 0.001) | 0.841 (se 0.581; sd 0.000) |

### S200 (density, activity, contagion, triangle1, ego(x))

| effect | ALAAMEE-SA | nwalaam-SA | ALAAMEE-EE10 | nwalaam-EE10 | nwalaam-EE30 |
|---|---|---|---|---|---|
| density | -1.309 (se 1.359; sd 0.053) | -1.297 (se 1.374; sd 0.013) | -1.184 (se 9.685; sd 0.009) | -1.188 (se 1.441; sd 0.014) | -1.187 (se 1.478; sd 0.008) |
| activity | -0.074 (se 0.270; sd 0.012) | -0.082 (se 0.272; sd 0.003) | -0.107 (se 2.018; sd 0.002) | -0.106 (se 0.300; sd 0.004) | -0.106 (se 0.305; sd 0.002) |
| contagion | 0.560 (se 0.123; sd 0.003) | 0.565 (se 0.126; sd 0.001) | 0.575 (se 0.928; sd 0.000) | 0.574 (se 0.140; sd 0.001) | 0.575 (se 0.135; sd 0.000) |
| triangle1 | -0.027 (se 0.077; sd 0.004) | -0.026 (se 0.078; sd 0.001) | -0.025 (se 0.549; sd 0.001) | -0.025 (se 0.086; sd 0.001) | -0.025 (se 0.085; sd 0.000) |
| ego(x) | 0.881 (se 0.308; sd 0.024) | 0.904 (se 0.308; sd 0.007) | 0.885 (se 2.289; sd 0.001) | 0.884 (se 0.376; sd 0.001) | 0.884 (se 0.365; sd 0.000) |

### S500 (density, activity, contagion, triangle1, ego(x))

| effect | ALAAMEE-SA | nwalaam-SA | ALAAMEE-EE10 | nwalaam-EE10 | nwalaam-EE30 |
|---|---|---|---|---|---|
| density | -3.126 (se 0.806; sd 0.047) | -3.155 (se 0.826; sd 0.015) | -2.792 (se 3.011; sd 0.009) | -2.793 (se 0.433; sd 0.002) | -2.790 (se 0.433; sd 0.003) |
| activity | 0.292 (se 0.156; sd 0.006) | 0.298 (se 0.157; sd 0.003) | 0.223 (se 0.479; sd 0.001) | 0.223 (se 0.072; sd 0.001) | 0.222 (se 0.072; sd 0.001) |
| contagion | 0.465 (se 0.087; sd 0.001) | 0.463 (se 0.086; sd 0.002) | 0.476 (se 0.612; sd 0.000) | 0.476 (se 0.094; sd 0.000) | 0.476 (se 0.094; sd 0.000) |
| triangle1 | -0.008 (se 0.051; sd 0.002) | -0.009 (se 0.051; sd 0.001) | -0.002 (se 0.343; sd 0.000) | -0.002 (se 0.052; sd 0.000) | -0.002 (se 0.052; sd 0.000) |
| ego(x) | 0.545 (se 0.197; sd 0.003) | 0.551 (se 0.198; sd 0.003) | 0.543 (se 1.526; sd 0.001) | 0.543 (se 0.234; sd 0.000) | 0.543 (se 0.233; sd 0.000) |

