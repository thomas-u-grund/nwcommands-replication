/* Minimal sampling profiler: LD_PRELOAD=./libsampler.so ; env PROF_OUT=prefix ; PROF_US = sampling interval in microseconds (default 1000).
   Records the interrupted program counter on SIGPROF (process CPU time) and writes <prefix>.<pid>.pcs plus the memory map at exit. */
#define _GNU_SOURCE
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>
#include <ucontext.h>
#include <unistd.h>
#define MAXS 4000000
static void *pcs[MAXS]; static volatile long n = 0;
static void handler(int sig, siginfo_t *si, void *uc) {
  (void)sig; (void)si; ucontext_t *u = (ucontext_t *)uc;
  long i = n; if (i < MAXS) { pcs[i] = (void *)u->uc_mcontext.gregs[REG_RIP]; n = i + 1; }
}
static void dump(void) {
  struct itimerval z; memset(&z, 0, sizeof z); setitimer(ITIMER_PROF, &z, NULL);
  const char *pre = getenv("PROF_OUT"); if (!pre || n < 100) return;
  char fn[512]; snprintf(fn, sizeof fn, "%s.%d.pcs", pre, (int)getpid()); FILE *f = fopen(fn, "w"); if (!f) return;
  FILE *m = fopen("/proc/self/maps", "r"); char line[1024];
  while (m && fgets(line, sizeof line, m)) fprintf(f, "M %s", line);
  if (m) fclose(m);
  for (long i = 0; i < n; i++) fprintf(f, "P %lx\n", (unsigned long)pcs[i]);
  fclose(f);
}
__attribute__((constructor)) static void init(void) {
  if (!getenv("PROF_OUT")) return;
  struct sigaction sa; memset(&sa, 0, sizeof sa); sa.sa_sigaction = handler; sa.sa_flags = SA_SIGINFO | SA_RESTART; sigemptyset(&sa.sa_mask);
  sigaction(SIGPROF, &sa, NULL);
  long us = getenv("PROF_US") ? atol(getenv("PROF_US")) : 1000;
  struct itimerval t; t.it_interval.tv_sec = 0; t.it_interval.tv_usec = us; t.it_value = t.it_interval; setitimer(ITIMER_PROF, &t, NULL);
  atexit(dump);
}
