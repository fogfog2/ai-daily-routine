// Analytic plate in millimetres. The central aperture is the same capsule as in experiment.py.
struct V { float x,y,z; };
__device__ V operator+(V a,V b){return {a.x+b.x,a.y+b.y,a.z+b.z};}
__device__ V operator-(V a,V b){return {a.x-b.x,a.y-b.y,a.z-b.z};}
__device__ V operator*(V a,float v){return {a.x*v,a.y*v,a.z*v};}
__device__ V operator*(V a,V b){return {a.x*b.x,a.y*b.y,a.z*b.z};}
__device__ float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
__device__ V unit(V a){return a*rsqrtf(1e-14f+dot(a,a));}
__device__ float sat(float a){return fminf(1.f,fmaxf(0.f,a));}
__device__ float sq(float a){return a*a;}
__device__ float len(float x,float y){return sqrtf(x*x+y*y);}
__device__ float join(float a,float b,float c){return fmaxf(fmaxf(a,b),.707107f*(a+b+c));}
__device__ float noise(float x,float y){
    unsigned int p=((unsigned int)(int)floorf(x))*1597334677u ^ ((unsigned int)(int)floorf(y))*3812015801u;
    p=(p^(p>>16))*0x7feb352du;p=(p^(p>>15))*0x846ca68bu;p^=p>>16;
    return ((float)(p&65535)/65535.f)-.5f;
}
__device__ float scene(V p,const float *g){
    float ax=fabsf(p.x)-29,ay=fabsf(p.y)-21;
    float edge=len(fmaxf(ax,0.f),fmaxf(ay,0.f))+fminf(0.f,fmaxf(ax,ay))-7;
    float top=fabsf(p.z+4.5f)-4.5f;
    float u=p.x-g[0],v=p.y-g[1];
    float cap=len(fmaxf(0.f,fabsf(g[2]*u+g[3]*v)-g[4]),g[2]*v-g[3]*u)-g[5];
    float screw=len(fabsf(p.x)-27,fabsf(p.y)-19);
    float body=join(edge,top,.78f);
    body=fmaxf(body,join(-cap,top,.55f));
    body=fmaxf(body,join(3.0f-screw,top,.26f));
    body=fmaxf(body,fminf(join(5.25f-screw,p.z,.32f),p.z+3.25f));
    return body;
}
__device__ V normal(V p,const float *g){
    const V a={.014f,0,0},b={0,.014f,0},c={0,0,.014f};
    return unit({scene(p+a,g)-scene(p-a,g),scene(p+b,g)-scene(p-b,g),scene(p+c,g)-scene(p-c,g)});
}
__device__ float soft(V p,V dir,const float*g){
    float a=1.f,t=.11f;
    for(int i=0;i<23&&t<55;i++){
        V q=p+dir*t;
        if(q.z>0.f) break;
        float d=scene(q,g);
        if(d<.005f)return 0.f;
        a=fminf(a,2.4f*d/t);
        t+=fmaxf(.075f,d*.94f);
    }
    return sat(a);
}
__device__ V cast(V p,V dir,const float*g){
    float dist=0;
    bool hit=false;
    for(int i=0;i<82;i++){
        V q=p+dir*dist;
        if(q.z<-9.02f)break;
        float d=scene(q,g);
        if(d<.0025f){hit=true;break;}
        dist+=d*.92f;
    }
    V light=unit({-.63f,.85f,1.15f});
    if(!hit){
        V q=p+dir*((-10.1f-p.z)/dir.z);
        float sh=soft(q,light,g);
        float ao=sat((scene(q,g)-1.f)*.097f);
        float val=.65f+.16f*sat((q.y-q.x*.35f)/90.f+.5f);
        float grid=(fabsf(remainderf(q.x,10.f))<.033f||fabsf(remainderf(q.y,10.f))<.033f)?.08f:0.f;
        return V{.94f,.98f,1.f}*((val-grid+.012f*noise(q.x*10,q.y*10))*(.33f+.67f*sh)*(.47f+.53f*ao));
    }
    V q=p+dir*dist, n=normal(q,g);
    float ao=0;
    for(int j=0;j<5;j++){
        float k=.24f*(1<<j);
        ao+=.2f*sat(scene(q+n*k,g)/k);
    }
    ao=ao*.72f+.28f;
    float sh=soft(q+n*.05f,light,g);
    float f=fabsf(dot(n,dir));
    V ref=dir-n*(2*dot(n,dir));
    V key=unit({-1.f,.6f,.8f});
    float lobe=powf(sat(dot(ref,key)),9.f);
    float band=expf(-14.f*sq(ref.x+.43f+.014f*q.x+.006f*q.y));
    float band2=expf(-78.f*sq(.32f-ref.y+.007f*q.y+.009f*q.x));
    float edge=powf(1.f-sat(f),3.f);
    float br=.055f+.19f*sat(ref.z+.16f)+.22f*sat(dot(n,light))*sh+.08f*sat(n.z)+.17f*edge;
    float hole=sat((-q.z-.4f)*.25f);
    float bore=1.f-sat((fmaxf(fabsf(q.x)-33.f,fabsf(q.y)-25.f))*.95f);
    float grain=noise(q.x*1.4f,q.y*114.f)*.08f+noise(q.x*.13f,q.y*32.f)*.12f+noise(q.x*48,q.y*48)*.06f;
    if(fabsf(n.z)<.42f)grain=noise(q.x*3.f+q.y*2.f,q.z*95.f)*.11f+.013f*sinf(q.z*61.f);
    float rings=.019f*sinf(34.f*len(q.x+52,q.y+171));
    float fres=.4f*sat(fabsf(n.z)*2.f)*(1-sat((fabsf(n.z)-.88f)*10.f));
    V col=V{.78f,.88f,.99f}*br+V{.76f,.86f,1.f}*(band*.49f+fres)+V{1.f,.95f,.81f}*(band2*.27f+lobe*.63f);
    col=col*((.46f+.54f*sh)*(1.f+grain+rings)*ao*(1.f-.76f*bore*hole));
    return col;
}
__device__ int byte(float a){return (int)(255.f*powf(sat(a),.4545f)+.5f);}
extern "C" __global__ void plate(unsigned char *pixels,int w,int h,int samples,float *g,float azimuth,float tilt,float width,float dx,float dy){
    int i=blockIdx.x*blockDim.x+threadIdx.x;
    if(i>=w*h)return;
    int col=i%w,row=i/w;
    float ca=cosf(azimuth),sa=sinf(azimuth),ct=cosf(tilt),st=sinf(tilt);
    V right={ca,sa,0},up={-sa*ct,ca*ct,st},dir={-sa*st,ca*st,-ct};
    V color={0,0,0};
    for(int y=0;y<samples;y++)for(int x=0;x<samples;x++){
        V center={dx,dy,-3.5f};
        V b=center+right*((col-w*.5f+(x+.5f)/samples)*width/w)+up*((h*.5f-row-(y+.5f)/samples)*width/w);
        color=color+cast(b+dir*((.12f-b.z)/dir.z),dir,g);
    }
    color=color*(1.f/(samples*samples));
    pixels[3*i+0]=byte(color.x);
    pixels[3*i+1]=byte(color.y);
    pixels[3*i+2]=byte(color.z);
}
