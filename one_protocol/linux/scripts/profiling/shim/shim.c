// LD_PRELOAD shim: wraps every plugin entry point stata_call() looked up through dlsym(), logs start/end (CLOCK_MONOTONIC, ns)
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <stdlib.h>
#define NSLOT 16
typedef int (*sc_t)(int, char **);
static sc_t real_fn[NSLOT]; static int nslot = 0;
static FILE *lf = NULL;
static inline long long now(void){ struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (long long)t.tv_sec * 1000000000LL + t.tv_nsec; }
static void logline(const char *kind, long long a, long long b, int slot){
    if (!lf) { const char *p = getenv("SHIM_LOG"); lf = fopen(p ? p : "/tmp/shim.log", "a"); if (!lf) return; setvbuf(lf, NULL, _IOLBF, 1 << 12); }
    fprintf(lf, "%s %d %lld %lld\n", kind, slot, a, b);
}
#define TRAMP(i) static int tramp##i(int argc, char **argv){ long long a = now(); int r = real_fn[i](argc, argv); long long b = now(); logline("C", a, b, i); return r; }
TRAMP(0) TRAMP(1) TRAMP(2) TRAMP(3) TRAMP(4) TRAMP(5) TRAMP(6) TRAMP(7) TRAMP(8) TRAMP(9) TRAMP(10) TRAMP(11) TRAMP(12) TRAMP(13) TRAMP(14) TRAMP(15)
static sc_t tramps[NSLOT] = {tramp0,tramp1,tramp2,tramp3,tramp4,tramp5,tramp6,tramp7,tramp8,tramp9,tramp10,tramp11,tramp12,tramp13,tramp14,tramp15};
typedef void *(*dlsym_t)(void *, const char *);
static dlsym_t real_dlsym = NULL;
void *dlsym(void *h, const char *name){
    if (!real_dlsym) real_dlsym = (dlsym_t)dlvsym(RTLD_NEXT, "dlsym", "GLIBC_2.2.5");
    void *p = real_dlsym(h, name);
    if (p && name && strcmp(name, "stata_call") == 0 && nslot < NSLOT) {
        // one wrapper per distinct plugin entry point
        for (int i = 0; i < nslot; i++) if ((void *)real_fn[i] == p) return (void *)tramps[i];
        real_fn[nslot] = (sc_t)p; logline("L", 0, 0, nslot); return (void *)tramps[nslot++];
    }
    return p;
}
__attribute__((destructor)) static void fin(void){ if (lf) fclose(lf); }
