/* LD_PRELOAD shim: cumulative bytes and calls of malloc, calloc, realloc.
   Written at exit to $SHIM_OUT. Peak live memory is NOT measured here.     */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static void*(*rm)(size_t); static void*(*rc)(size_t,size_t); static void*(*rr)(void*,size_t);
static uint64_t nb,nc; static char boot[65536]; static size_t bootp; static int init;
static void ini(void){ if(init)return; init=1; rm=dlsym(RTLD_NEXT,"malloc"); rc=dlsym(RTLD_NEXT,"calloc"); rr=dlsym(RTLD_NEXT,"realloc"); }
void*malloc(size_t s){ if(!rm){ if(init){void*p=boot+bootp; bootp+=(s+15)&~15UL; return p;} ini(); }
  __atomic_add_fetch(&nb,s,0); __atomic_add_fetch(&nc,1,0); return rm(s);}
void*calloc(size_t a,size_t b){ if(!rc){ if(init){void*p=boot+bootp; bootp+=(a*b+15)&~15UL; memset(p,0,a*b); return p;} ini(); if(!rc){void*p=boot+bootp; bootp+=(a*b+15)&~15UL; memset(p,0,a*b); return p;} }
  __atomic_add_fetch(&nb,a*b,0); __atomic_add_fetch(&nc,1,0); return rc(a,b);}
void*realloc(void*p,size_t s){ if(!rr) ini(); __atomic_add_fetch(&nb,s,0); __atomic_add_fetch(&nc,1,0); return rr(p,s);}
void free(void*p){ static void(*rf)(void*); if((char*)p>=boot&&(char*)p<boot+sizeof boot)return; if(!rf)rf=dlsym(RTLD_NEXT,"free"); rf(p);}
__attribute__((destructor)) static void dump(void){ const char*o=getenv("SHIM_OUT"); if(!o)return; FILE*f=fopen(o,"w"); if(!f)return;
  fprintf(f,"{\"cum_alloc_bytes\":%llu,\"alloc_calls\":%llu}\n",(unsigned long long)nb,(unsigned long long)nc); fclose(f);}
