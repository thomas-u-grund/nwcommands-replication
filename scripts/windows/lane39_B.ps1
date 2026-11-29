$env:BENCH = "C:\Users\<USER>\bench_v339\B"; $env:R46="1"; $env:BENCH_PROCS="1"; $env:MAXREPS="5"
$env:OMP_NUM_THREADS="1"; $env:MKL_NUM_THREADS="1"; $env:OPENBLAS_NUM_THREADS="1"
$env:BENCH_LANE="B"; $env:BENCH_CPUS="8"
foreach($st in "sbm","lsm","ergm","saom_extra"){ "=== $st start " + (Get-Date -f s); & "C:\Users\<USER>\tools\python\python.exe" "C:\Users\<USER>\bench_v339\B\scripts\plan_windows.py" $st; "=== $st end exit $LASTEXITCODE " + (Get-Date -f s) }
"DONE" | Out-File "C:\Users\<USER>\bench_v339\B\logs\lane39_B.done"