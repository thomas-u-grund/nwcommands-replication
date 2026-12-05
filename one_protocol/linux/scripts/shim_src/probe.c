#include "stplugin.h"
#include <stdio.h>
#include <time.h>
#include <stdlib.h>
STDLL stata_call(int argc, char *argv[]){
    struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t);
    const char *p = getenv("SHIM_LOG"); FILE *f = fopen(p ? p : "/tmp/shim.log", "a"); if (!f) return 0;
    fprintf(f, "M %s %lld\n", argc > 0 ? argv[0] : "-", (long long)t.tv_sec * 1000000000LL + t.tv_nsec); fclose(f); return 0;
}
