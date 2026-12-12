/* C89 probes. External declarations prevent the compiler from seeing callees. */
void out(void *);
void use(int);
int sample(void);
extern float value;
extern double total;
extern int count;
typedef struct { char bytes[5]; } Five;
typedef struct { float lo,hi; } Pair;

void abc(void) { int a,b,c; out(&a); out(&b); out(&c); }
void cba(void) { int c,b,a; out(&a); out(&b); out(&c); }
void use_cba(void) { int a,b,c; out(&c); out(&b); out(&a); }
void hot_b(void) { int a,b,c; out(&a); out(&b); out(&c); out(&b); out(&b); }
void loop_b(int n) { int a,b,c; out(&a); while(n--) out(&b); out(&c); }
void blocks(void) { int a; out(&a); {int b; out(&b);} {int c; out(&c);} }
void scoped(void) { int a,c; out(&a); {int b; out(&b);} out(&c); }
void mixed(void) { double a; float b; int c; Five d; short e; char f;
    out(&a); out(&b); out(&c); out(&d); out(&e); out(&f); }
void reverse(void) { char f; short e; Five d; int c; float b; double a;
    out(&a); out(&b); out(&c); out(&d); out(&e); out(&f); }
void with_pair(void) { Pair p; double d; int x; out(&p.lo); out(&p.hi); out(&d); out(&x); }
void dead(void) { int a,b,c; double unused; Five unused2; out(&a); out(&b); out(&c); }
void optimized(int x) { int a=x+1; use(a); }
void escaped(int x) { int a=x+1; out(&a); }
int identity(int x) { return x; }
float from_int(int x) { return x; }
float from_mem(void) { return count; }
float from_uint(unsigned x) { return x; }
int to_int(float x) { return (int)x; }
int to_int_mem(void) { return (int)value; }
void to_mem(void) { count=(int)value; }
int to_pair(float x,float y) { return (int)x+(int)y; }
void repeated(void) { value=sample(); total=sample(); }
int compare_int(float x) { return x>0; }
int compare_real(float x) { return x>0.0; }
float compare_square(float x) { float d=x*x; if (d>0.0) d+=x; return d; }
float compare_single(float x) { float d=x*x; if (d>0) d+=x; return d; }
int plain(int x) { int a=x+1,b=x+2; use(a); use(b); return a+b; }
int many(int x) { int a=x+1,b=x+2; use(a); use(b); use(b); use(b); return a+b; }
int loop(int x) { int a=x+1,b=x+2; use(a); while(x--) use(b); return a+b; }
int nested(int x,int y) { int a=x+1,b=x+2; use(a); while(x--){int i;for(i=0;i<y;i++) use(b);} return a+b; }
int pressure(void) {
    int a=sample(),b=sample(),c=sample(),d=sample(),e=sample(),f=sample(),g=sample();
    use(a);use(b);use(c);use(d);use(e);use(f);use(g);
    return a+b+c+d+e+f+g;
}
int pressure_hot(void) {
    int a=sample(),b=sample(),c=sample(),d=sample(),e=sample(),f=sample(),g=sample();
    use(a);use(b);use(c);use(d);use(e);use(f);use(g);use(g);use(g);
    return a+b+c+d+e+f+g;
}
int pressure_loop(int n) {
    int a=sample(),b=sample(),c=sample(),d=sample(),e=sample(),f=sample(),g=sample();
    use(a);use(b);use(c);use(d);use(e);use(f);while(n--)use(g);
    return a+b+c+d+e+f+g;
}

int cost0(int n) {
    int b=sample();
    if(n>0) { use(b); }
    return b;
}
int cost1(int n) {
    int b=sample(), i;
    if(n>0) { for (i=0;i<n;i++) use(b); }
    return b;
}
int cost2(int n) {
    int b=sample(), i,j;
    if(n>0) { for (i=0;i<n;i++) for (j=0;j<n;j++) use(b); }
    return b;
}
int cost3(int n) {
    int b=sample(), i,j,k;
    if(n>0) { for (i=0;i<n;i++) for (j=0;j<n;j++) for (k=0;k<n;k++) use(b); }
    return b;
}
int cost4(int n) {
    int b=sample(), i,j,k,l;
    if(n>0) { for (i=0;i<n;i++) for (j=0;j<n;j++) for (k=0;k<n;k++) for (l=0;l<n;l++) use(b); }
    return b;
}
int cost5(int n) {
    int b=sample(), i,j,k,l,m;
    if(n>0) { for (i=0;i<n;i++) for (j=0;j<n;j++) for (k=0;k<n;k++) for (l=0;l<n;l++) for (m=0;m<n;m++) use(b); }
    return b;
}
int cost6(int n) {
    int b=sample(), i,j,k,l,m,p;
    if(n>0) { for (i=0;i<n;i++) for (j=0;j<n;j++) for (k=0;k<n;k++) for (l=0;l<n;l++) for (m=0;m<n;m++) for (p=0;p<n;p++) use(b); }
    return b;
}

#include <math.h>
float root_real(float x,float y) {
    float d=x*x+y*y;
    if(d>0.0) d=sqrt(d);
    return d;
}
float root_int(float x,float y) {
    float d=x*x+y*y;
    if(d>0) d=sqrt(d);
    return d;
}
float split_pair(float x,float y) {
    Pair p;
    p.lo=x;
    p.hi=y;
    if(x>y) {p.lo=y; p.hi=x;}
    return p.hi-p.lo;
}
void three_double(void) { int i; double a,b,c; out(&i);out(&a);out(&b);out(&c); }
void three_double_rev(void) { double c,b,a; int i; out(&i);out(&a);out(&b);out(&c); }

int cost_twice(int n) { int b=sample(); if(n>0) {use(b);use(b);} return b; }
int cost_thrice(int n) { int b=sample(); if(n>0) {use(b);use(b);use(b);} return b; }
int cost_loop_twice(int n) {
    int b=sample(),i;
    if(n>0) for(i=0;i<n;i++) {use(b);use(b);}
    return b;
}
