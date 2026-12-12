// Heat diffusion demonstration bench in mm. 100 x 12 x 6 test bar, sensors at 20,50,80.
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

__device__ float cuboid(V p,V half,float r){
    V d={fabsf(p.x)-half.x+r,fabsf(p.y)-half.y+r,fabsf(p.z)-half.z+r};
    return fminf(fmaxf(d.x,fmaxf(d.y,d.z)),0.f)+sqrtf(sq(fmaxf(0,d.x))+sq(fmaxf(0,d.y))+sq(fmaxf(0,d.z)))-r;
}
__device__ float nearest(float x){return x-fminf(1.f,fmaxf(-1.f,roundf(x/30)))*30;}
__device__ float field(V p,int &id) {
    id=1;
    float x=fabsf(p.x),y=fabsf(p.y),z=p.z;
    float d=cuboid({p.x,p.y,z+3},{50,6,3},.56f);
    float a=cuboid({x-58,y,z+5},{8,16,9},1.15f);
    float r=len(x-58,y-10);
    a=fmaxf(a,fminf(3.58f-r,z-1.12f));
    a=fmaxf(a,fminf(.66f-fabsf(remainderf(x-58,3.3f)),fminf(y-4.35f,z-1.4f)));
    float screw=join(r-2.92f,fabsf(z-2.3f)-1.33f,.28f);
    float hex=fmaxf(fabsf(x-58.f),.5f*fabsf(x-58.f)+.8660254f*fabsf(y-10.f));
    screw=fmaxf(screw,fminf(1.38f-hex,z-1.58f));
    if(a<d){id=2;d=a;}
    if(screw<d){id=3;d=screw;}
    float u=nearest(p.x);
    float foot=join(len(u,p.y)-2.62f,fabsf(z-.55f)-.6f,.33f);
    if(foot<d){id=4;d=foot;}
    float probe=join(len(u,p.y)-1.97f,fabsf(z-1.8f)-1.02f,.42f);
    if(probe<d){id=5;d=probe;}
    float sleeve=join(len(u,z-1.7f)-.92f,fabsf(p.y-3.0f)-2.35f,.26f);
    if(sleeve<d){id=5;d=sleeve;}
    float wire=fmaxf(len(u-.65f*sinf(.13f*p.y),z-1.6f-.22f*sinf(.25f*p.y))-.61f,3.1f-p.y);
    if(wire<d){id=6;d=wire;}
    return d;
}
__device__ float scene(V p,const float*){int id;return field(p,id);}
__device__ V normal(V p,const float *g){
    const V a={.014f,0,0},b={0,.014f,0},c={0,0,.014f};
    return unit({scene(p+a,g)-scene(p-a,g),scene(p+b,g)-scene(p-b,g),scene(p+c,g)-scene(p-c,g)});
}
__device__ float soft(V p,V dir,const float*g){
    float a=1.f,t=.11f;
    for(int i=0;i<23&&t<55;i++){
        V q=p+dir*t;
        if(q.z>4.1f) break;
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
    for(int i=0;i<112;i++){
        V q=p+dir*dist;
        if(q.z<-14.2f)break;
        float d=scene(q,g);
        if(d<.0025f){hit=true;break;}
        dist+=d*.92f;
    }
    V light=unit({-.63f,.85f,1.15f});
    if(!hit){
        V q=p+dir*((-14.5f-p.z)/dir.z);
        float sh=soft(q,light,g);
        float ao=sat((scene(q,g)-1.f)*.097f);
        float val=.65f+.16f*sat((q.y-q.x*.35f)/90.f+.5f);
        float grid=(fabsf(remainderf(q.x,10.f))<.033f||fabsf(remainderf(q.y,10.f))<.033f)?.08f:0.f;
        return V{.94f,.98f,1.f}*((val-grid+.01f*noise(q.x*10,q.y*10))*(.60f+.40f*sh)*(.65f+.35f*ao));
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

    int id; field(q,id);
    float grain=.9f+.12f*noise(q.x*1.25f,q.y*95.f)+.07f*noise(q.x*90,q.z*12);
    float shine=.09f+.8f*band+.42f*band2+.26f*lobe+.15f*edge;
    V c={.85f,.91f,.99f};
    if(id==2)c={.21f,.32f,.42f};
    if(id==3)c={.70f,.77f,.83f};
    if(id==4)c={.96f,.60f,.16f};
    if(id==5)c={.043f,.066f,.092f};
    if(id==6)c={.80f,.069f,.012f};
    if(id==1)c={1.f,.49f,.19f};
    V col=(c*br+V{1,1,1}*shine*(id==5?.05f:id==6?.18f:id==2?.31f:.67f))*(grain*ao*(.64f+.36f*sh));
    if(id==1 && g[0]>0){
        float u=sat((q.x+50.f)/100)*100;
        int l=min(99,(int)u);
        float temp=g[1+l]+(u-l)*(g[2+l]-g[1+l]);
        float level=sat((temp-20.f)/60)*6;
        V pal[7]={{.01f,.05f,.17f},{.01f,.24f,.48f},{.03f,.59f,.53f},{.83f,.76f,.245f},{1,.329f,.035f},{.845f,.074f,.02f},{.37f,.008f,.03f}};
        int j=min(5,(int)level);
        col=col*(1-g[0])+(pal[j]*(1-(level-j))+pal[j+1]*(level-j))*g[0]*(.53f+.47f*sat(n.z));
    }
    return col;
}
__device__ int byte(float a){return (int)(255.f*powf(sat(a),.4545f)+.5f);}
extern "C" __global__ void rig(unsigned char *pixels,int w,int h,int samples,float *g,float azimuth,float tilt,float width,float dx,float dy){
    int i=blockIdx.x*blockDim.x+threadIdx.x;
    if(i>=w*h)return;
    int col=i%w,row=i/w;
    float ca=cosf(azimuth),sa=sinf(azimuth),ct=cosf(tilt),st=sinf(tilt);
    V right={ca,sa,0},up={-sa*ct,ca*ct,st},dir={-sa*st,ca*st,-ct};
    V color={0,0,0};
    for(int y=0;y<samples;y++)for(int x=0;x<samples;x++){
        V center={dx,dy,-3.5f};
        V b=center+right*((col-w*.5f+(x+.5f)/samples)*width/w)+up*((h*.5f-row-(y+.5f)/samples)*width/w);
        color=color+cast(b+dir*((4.35f-b.z)/dir.z),dir,g);
    }
    color=color*(1.f/(samples*samples));
    pixels[3*i+0]=byte(color.x);
    pixels[3*i+1]=byte(color.y);
    pixels[3*i+2]=byte(color.z);
}
