/* optimal-parse LZS encoder.  gcc -O2 -shared -o tools/lzs.dll tools/lzs.c */
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8; typedef unsigned int u32;
__declspec(dllexport) int lzs(const u8*s,int n,int lb,u8*out,int cap){
  int maxd=(65535>>lb), maxl=((1<<lb)-1)+3, i;
  int *head=malloc(sizeof(int)<<16),*prev=malloc(sizeof(int)*(n+1)),*len=calloc(n+4,sizeof(int)),*dst=calloc(n+4,sizeof(int)),*cost=malloc(sizeof(int)*(n+2));
  for(i=0;i<65536;i++)head[i]=-1;
  for(i=0;i+2<n;i++){
    u32 h=((s[i]*0x9E5F)^(s[i+1]*0x3D1)^(s[i+2]*0x11))&0xffff; int best=2,bd=0,lim=n-i<maxl?n-i:maxl;
    for(int j=head[h];j>=0&&i-j<=maxd;j=prev[j]){
      if(s[j+best]!=s[i+best]&&best<lim)continue;
      int l=0; while(l<lim&&s[j+l]==s[i+l])l++;
      if(l>best){best=l;bd=i-j;if(l==lim)break;}
    }
    if(bd){len[i]=best;dst[i]=bd;}
    prev[i]=head[h];head[h]=i;
  }
  cost[n]=0;
  for(i=n-1;i>=0;i--){ int c=9+cost[i+1],b=1; for(int l=3;l<=len[i];l++){int q=17+cost[i+l];if(q<c){c=q;b=l;}} cost[i]=c; len[i]=b; }
  int o=0,fp=-1,k=32; u32 fl=0;
  for(i=0;i<n;){
    if(k==32){ if(fp>=0)memcpy(out+fp,&fl,4); if(o+4>cap){o=-1;goto end;} fp=o;o+=4;fl=0;k=0; }
    if(o+2>cap){o=-1;goto end;}
    if(len[i]<3){fl|=1u<<k;out[o++]=s[i];i++;}
    else{u32 w=(dst[i]<<lb)|(len[i]-3);out[o++]=w>>8;out[o++]=w;i+=len[i];}
    k++;
  }
  if(fp>=0)memcpy(out+fp,&fl,4);
end: free(head);free(prev);free(len);free(dst);free(cost);return o;
}
