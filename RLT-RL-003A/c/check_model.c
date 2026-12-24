/* check_model INSTANCE.cnf WORD : independent certificate of a SAT witness.
   WORD is n symbols T/F, x1 first. Exit 0 if every clause holds, 1 otherwise.
   Shares no code with any method.                                           */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int c,char**v){ if(c<3)return 2; FILE*f=fopen(v[1],"r"); if(!f)return 2; char*w=v[2]; int n=strlen(w);
  char line[1<<16]; int nv=-1,nc=-1,bad=0,cl=0;
  while(fgets(line,sizeof line,f)){ if(line[0]=='c')continue; if(line[0]=='p'){sscanf(line,"p cnf %d %d",&nv,&nc); if(nv!=n){printf("length %d != %d\n",n,nv);return 1;} continue;}
    char*s=line; int x,ok=0,any=0,off; while(sscanf(s,"%d%n",&x,&off)==1){ s+=off; if(x==0){ if(any){cl++; if(!ok){bad++;} } ok=0; any=0; continue;} any=1;
      int var=abs(x); if(var<1||var>n){printf("var out of range\n");return 1;} if((w[var-1]=='T')==(x>0)) ok=1; } }
  if(cl!=nc){printf("clauses %d != %d\n",cl,nc);return 1;}
  printf(bad?"REJECT %d clauses falsified\n":"ACCEPT\n",bad); return bad?1:0;}
