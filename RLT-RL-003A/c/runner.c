/* runner: run a command under an address-space cap and a CPU/wall limit; report
   exit class, CPU, wall, peak RSS, and user-space instructions retired when the
   kernel permits perf_event_open (else NOT_AVAILABLE). MEASURED tier only.
   usage: runner TIMEOUT_S MEMCAP_MIB OUTJSON -- cmd args...                */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <signal.h>
#include <time.h>
#include <sys/wait.h>
#include <sys/time.h>
#include <sys/resource.h>
#include <sys/ioctl.h>
#include <sys/syscall.h>
#include <linux/perf_event.h>
static pid_t child;
static void on_alarm(int s){(void)s; if(child>0) kill(child,SIGKILL);}
int main(int argc,char**argv){
  if(argc<6||strcmp(argv[4],"--")){fprintf(stderr,"usage\n");return 2;}
  double tmo=atof(argv[1]); long cap=atol(argv[2]); const char*out=argv[3];
  struct perf_event_attr pa; memset(&pa,0,sizeof pa);
  pa.type=PERF_TYPE_HARDWARE; pa.size=sizeof pa; pa.config=PERF_COUNT_HW_INSTRUCTIONS;
  pa.disabled=1; pa.enable_on_exec=1; pa.inherit=1; pa.exclude_kernel=1; pa.exclude_hv=1;
  int pfd=-1; int sync[2]; if(pipe(sync))return 2;
  struct timespec t0,t1; clock_gettime(CLOCK_MONOTONIC,&t0);
  child=fork();
  if(child==0){ close(sync[1]); char c; if(read(sync[0],&c,1)<0)_exit(127);
    struct rlimit r={cap*1024L*1024L,cap*1024L*1024L}; if(cap>0) setrlimit(RLIMIT_AS,&r);
    execvp(argv[5],argv+5); _exit(127);}
  pfd=syscall(SYS_perf_event_open,&pa,child,-1,-1,0);
  if(write(sync[1],"g",1)<0){} close(sync[1]);
  signal(SIGALRM,on_alarm); struct itimerval it={{0,0},{(long)tmo,(long)((tmo-(long)tmo)*1e6)}}; setitimer(ITIMER_REAL,&it,0);
  int st; struct rusage ru; wait4(child,&st,0,&ru);
  clock_gettime(CLOCK_MONOTONIC,&t1);
  double wall=(t1.tv_sec-t0.tv_sec)+(t1.tv_nsec-t0.tv_nsec)/1e9;
  long long ins=-1; if(pfd>=0){ if(read(pfd,&ins,sizeof ins)!=sizeof ins) ins=-1; }
  const char*cls; int code=-1;
  if(WIFEXITED(st)){code=WEXITSTATUS(st); cls=code==0?"EXIT_0":(code==3?"OOM":"EXIT_N");}
  else if(WTERMSIG(st)==SIGKILL && wall>=tmo-0.05) cls="TIMEOUT"; else cls="SIGNAL";
  FILE*f=fopen(out,"w"); if(!f)return 2;
  fprintf(f,"{\"class\":\"%s\",\"exit\":%d,\"signal\":%d,\"wall_s\":%.4f,\"user_s\":%.4f,\"sys_s\":%.4f,\"maxrss_kib\":%ld,",
    cls,code,WIFSIGNALED(st)?WTERMSIG(st):0,wall,ru.ru_utime.tv_sec+ru.ru_utime.tv_usec/1e6,ru.ru_stime.tv_sec+ru.ru_stime.tv_usec/1e6,ru.ru_maxrss);
  if(ins>=0) fprintf(f,"\"instructions_u\":%lld}\n",ins); else fprintf(f,"\"instructions_u\":\"NOT_AVAILABLE\"}\n");
  fclose(f); return 0;}
