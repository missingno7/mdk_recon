// Compare possible phases of one temporary of the PS1-based probe using the measured frame and constraints from the oracle.
#define main layoutmain
#include "layout.cpp"
#undef main
int main(int argc,char **argv){
 load(argv[1]);init();int count=0;
 // Leave gaps for distinct temporary IDs. An alias retains its parent ID.
 for(int i=1;i<=N+M+L;i++)it[i].id*=2;
 for(int k=0;k<N;k++)for(int size:{4,8}){
    copy(origin,origin+k,v);v[k]=501;copy(origin+k,origin+N,v+k+1);
    it[501].id=it[k+1].id+1;it[501].w=size;it[501].last=0;
    int len=rough(v,N+1,M);
    for(int p=0;p<L;++p){
        int l=0;
        for(int i=0;i<L;i++)if(i!=p)out[l++]=N+M+i+1;
        copy(w,w+len,out+l);
        int e=assign(out,l+len);
        if(e<best || e==0){
            if(e>0)printf("idx %d size %d late %d miss %d\n",k,size,p,e);
            else {printf("hit %d %d %d\n",k,size,p);count++;}
            best=min(best,e);if(e>0)prdiff();
        }
    }
 }
 printf("best %d hitcount %d\n",best,count);
}

