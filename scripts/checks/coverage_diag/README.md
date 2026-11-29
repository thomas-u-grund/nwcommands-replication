# Checks behind the paper's statements on the SAOM effects avDeg, outMore_ego, isolatePop and primCompress

Run on 2026-11-29 (macOS, StataNow 19.5 MP, RSiena 1.6.14).

1. Make an empty work folder and set the environment variable `DIAG` to its full path. In it, create the folders `plus` and `personal` and clone
   `nwcommands` (tag v3.39.0) and `nwsaom` (tag v1.9.2).
2. From that folder: `Rscript <this folder>/export_waves.R` writes the three Glasgow waves; `Rscript <this folder>/isolatepop_identified_generate.R`
   writes the three simulated data sets.
3. R scripts: `rsiena_*.R` and `isolatepop_identified_rsiena.R`. Stata: copy a `nwsaom_*.do` file into the work folder and run it there
   (batch mode does not handle spaces in the path of a do-file without extra quoting).

The `.do` files load the macOS plug-ins (`lib/plugins/macos`); on Linux or Windows change that folder name.
