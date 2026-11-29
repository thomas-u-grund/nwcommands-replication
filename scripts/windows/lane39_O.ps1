$env:BENCH = "C:\Users\<USER>\bench_v339\B"; $env:OPTBLAS="1"; $env:BENCH_PROCS="1"; $env:MAXREPS="5"
$env:OMP_NUM_THREADS="1"; $env:MKL_NUM_THREADS="1"; $env:OPENBLAS_NUM_THREADS="1"
$env:BENCH_LANE="O"; $env:BENCH_CPUS="8"
"=== optblas start " + (Get-Date -f s); & "C:\Users\<USER>\tools\python\python.exe" "C:\Users\<USER>\bench_v339\B\scripts\plan_windows.py" sbm sbm_optblas.csv; "=== optblas end exit $LASTEXITCODE " + (Get-Date -f s)
Remove-Item Env:OPTBLAS; Remove-Item Env:BENCH_LANE
$env:BENCH_CPUS="8"; $env:REPS="3"
"=== tp3 start " + (Get-Date -f s); & "C:\Users\<USER>\tools\python\python.exe" "C:\Users\<USER>\bench_v339\tp3\scripts\tp_run_win.py"; "=== tp3 end exit $LASTEXITCODE " + (Get-Date -f s)
"DONE" | Out-File "C:\Users\<USER>\bench_v339\B\logs\lane39_O.done"