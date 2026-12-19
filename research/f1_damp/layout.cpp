// Diagnostic inverse of WCC386 temp sorting. No binary input or code generation.
#include <algorithm>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <vector>
#include <map>
#include <string>
using namespace std;
struct Item {int id,off,w,s[3],drop,home,b,e,last,want,got;char name[32];};
Item it[640]; int N,M,L,origin[640],desc[640],v[640],w[640],base[640],idx[1000],whereat[640];
int loc[640],out[640],best=10000,tries,good,prefix[20],tally[60],bestdist=1000;
void load(const char* path) {
    FILE *f=fopen(path,"r"); if(!f)exit(1);fscanf(f,"%d%d%d",&N,&M,&L);
    for(int i=1;i<=N+M+L;++i){
        auto &x=it[i]; fscanf(f,"%d%d%d%d%d%d%d%d%d%d%d%d%d%s",&x.id,&x.off,&x.w,&x.s[0],&x.s[1],&x.s[2],&x.drop,&x.home,&x.b,&x.e,&x.last,&x.want,&x.got,x.name);
        origin[i-1]=i;
        if(!x.off) idx[x.id]=i;
        if(x.want)whereat[x.want]=i;
    } fclose(f);
    for(int i=501;i<=590;i++){it[i].id=500+i;it[i].w=4;}
}
template<bool sizeSort> void shell(int *a,int n,int pass){
    int h=0;
    for(int i=0;i<n;++i){
        int j=a[i];auto &t=it[j];
        desc[j]=sizeSort ? t.w : (t.last? 50000 : t.s[pass]? -t.s[pass] : 20000-t.id);
    }
    for(int d=n;;h^=1){
        d=d/2+h; if(!d)d=1;
        bool ch;
        do{
            ch=false;
            for(int i=0;i<n-d;i++){
                int x=a[i],y=a[i+d];
                if(desc[x]>desc[y] || (sizeSort && desc[x]==desc[y] && it[x].id==it[y].id && it[x].off<it[y].off)){
                    a[i]=y;a[i+d]=x;ch=true;
                }
            }
        }while(ch);
        if(d==1)break;
    }
}
int rough(int *a,int n,int m){
    shell<false>(a,n,0);
    int len=0;
    for(int i=0;i<m;i++)w[len++]=N+i+1;
    for(int i=0;i<n;i++)if(!it[a[i]].drop)w[len++]=a[i];
    shell<false>(w,len,1);shell<false>(w,len,2);
    return len;
}
int assign(int *a,int n,bool check=false){
    shell<true>(a,n,0);
    int pos=20,used=0,err=0,cap[24],at[24],head[24],next[640];
    for(int i=0;i<n;++i){
        int x=a[i];auto &t=it[x];if(!t.home)continue;
        int offset=0;
        if(t.b){
            int j;
            for(j=used-1;j>=0;--j)if(t.w<=cap[j]){
                int k=head[j];while(k && (t.b>it[k].e || t.e<it[k].b))k=next[k];
                if(!k)break;
            }
            if(j<0){
                j=used++;cap[j]=t.w;at[j]=pos+t.w;pos+=t.w;head[j]=0;
            }
            next[x]=head[j];head[j]=x;offset=at[j];
        } else {pos+=t.w;offset=pos;}
        if(t.want && t.want!=offset)err++;
        loc[x]=offset;
        if(check && t.got!=offset){printf("mismatch %d %s %d vs %d\n",x,t.name,offset,t.got);exit(1);}
    }
    return err;
}
int dist(){
    // Count inversions of visible values in each size class relative to the original.
    int d=0;
    for(int i=1;i<=N+M;i++)if(it[i].want)
        for(int j=1;j<=N+M;j++)if(it[j].want>it[i].want && it[i].w==it[j].w && loc[i]>=loc[j])d++;
    return d;
}
int countmiss(){
    int r[64],n=0;
    for(int j=1;j<=N+M;j++)if(it[j].want){
        int h=it[j].want;
        if((h==88||h==116) && j!=whereat[h])continue;
        int a=0;
        while(a<n && it[r[a]].want<h)a++;
        for(int k=n;k>a;k--)r[k]=r[k-1];
        r[a]=j;n++;
    }
    int z[64];int l=0;
    for(int i=0;i<n;i++){
        int x=loc[r[i]];
        int k=lower_bound(z,z+l,x)-z;z[k]=x;if(k==l)++l;
    }
    int d=n-l;for(int j=1;j<=N+M;j++)if((it[j].want==88 || it[j].want==116)&&loc[j]!=loc[whereat[it[j].want]])d++;
    return d;
}
void prdiff(){
    for(int k=24;k<=340;k+=4)for(int j=1;j<=N+M+L;j++)
        if(it[j].want==k && k!=loc[j])printf(" %s:%x",it[j].name,loc[j]);
    puts("");
}
void init(){
    copy(origin,origin+N,v);
    int n=rough(v,N,M);
    copy(origin+N+M,origin+N+M+L,out);copy(w,w+n,out+L);
    int err=assign(out,n+L,true);
    printf("replay ok, %d+%d=%d, miss %d order %d\n",L,n,n+L,err,countmiss()); prdiff();
}
int main(int argc,char **argv){
    load(argv[1]);init();
    return 0;
}
