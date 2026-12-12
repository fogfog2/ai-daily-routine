// Orthographic capsule rasterization. Each block scans one primitive's projected box.
extern "C" __global__ void draw(unsigned long long *z, float *p, int w, int h) {
    p+=blockIdx.x*10;
    float x=p[0],y=p[1],d=p[2],a=p[3]-x,b=p[4]-y,c=p[5]-d,r=p[6];
    int x0=max(0,(int)(fminf(x,p[3])-r-1)), y0=max(0,(int)(fminf(y,p[4])-r-1));
    int nx=min(w,(int)(fmaxf(x,p[3])+r+2))-x0,ny=min(h,(int)(fmaxf(y,p[4])+r+2))-y0;
    if(nx<=0||ny<=0)return;
    float m=a*a+b*b, l=m+c*c, proj=rsqrtf(fmaxf(m*l,1e-9f));
    for(int i=threadIdx.x;i<nx*ny;i+=blockDim.x) {
        int X=x0+i%nx,Y=y0+i/nx;
        float u=X+.5f-x,v=Y+.5f-y;
        float t=(u*a+v*b)/fmaxf(m,1e-8f);
        float q=u-t*a,s=v-t*b,rr=r*r-q*q-s*s;
        if(rr<=0)continue;
        t+=c*sqrtf(rr)*proj;
        if(m<1e-8f)t=c>0?1:0;
        t=__saturatef(t);q=u-t*a;s=v-t*b;rr=r*r-q*q-s*s;
        if(rr<=0)continue;
        float front=sqrtf(rr),dep=d+c*t+front;
        float lambert=__saturatef((-.35f*q-.78f*s+.50f*front)/r);
        float spec=powf(__saturatef((-.28f*q-.47f*s+.836f*front)/r),21.f);
        float edge=powf(1.f-front/r,3.f);
        float I=.56f+.52f*lambert;
        float K=75*spec+32*edge;
        unsigned rgb=0;
        for(int j=7;j<10;j++)rgb=rgb*256+min(255,(int)(p[j]*I+K));
        atomicMax(z+Y*w+X, ((unsigned long long)((dep+40000.f)*256)<<32)|rgb);
    }
}
