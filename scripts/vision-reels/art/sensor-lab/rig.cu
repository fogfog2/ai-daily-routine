// Four analytic, dimensioned cutaway models. Global scale is illustrative.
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

__device__ float profile(const float*g,float x){
    float t=sat((x+50.f)*.01f)*100;
    int i=min(99,(int)t);
    return g[3+i]+(t-i)*(g[4+i]-g[3+i]);
}
__device__ float cylinder(float x,float y,float z,float h,float r){
    return join(len(y,z)-r,fabsf(x)-h,.32f);
}
__device__ void part(float d,int id,float &h,int &tag){
    if(d<h){h=d;tag=id;}
}
__device__ float field(V p,int &tag,const float*g){
    float x=p.x,y=p.y,z=p.z,ax=fabsf(x),ay=fabsf(y),h=999.f;
    tag=0;
    int type=(int)g[0];
    if(type==0){
        float foot=cuboid({x,y,z+14},{63,19,4},2);
        foot=fmaxf(foot,2.25f-len(ax-56,ay-14));
        part(foot,2,h,tag);
        part(cylinder(x,ay-9,z+4,54,3.4),3,h,tag);
        part(cuboid({ax-49,y,z+4},{5,13,7},1),7,h,tag);
        float u=x-g[1];
        float a=cuboid({u,y,z-3},{17,15,4},1.4f);
        a=fmaxf(a,2.05f-len(fabsf(u)-12,ay-10));
        part(a,3,h,tag);
        part(cuboid({u,ay-9,z+4},{14,5,5.3f},1),2,h,tag);
        part(cuboid({u,y,z-8},{9,8,1.3f},.65f),1,h,tag);
        part(cuboid({u,y,z-11},{6,5,2.25f},.8f),5,h,tag);
        part(cylinder(x,y,z+6,49,1.35f+.18f*sinf(x*3.14f)),4,h,tag);
        part(cuboid({u,y+15,z-2},{6,1.4f,1.6f},.42f),6,h,tag);
    }else if(type==1){
        float a=cuboid({x,y,z+14},{61,24,4},1.8f);
        part(fmaxf(a,2.55f-len(ax-55,ay-19)),2,h,tag);
        float height=profile(g,x);
        float face=cuboid({x,y,z+2.7f},{50,16,7.4f},.86f);
        part(fmaxf(face,(z-height)*.43f),3,h,tag);
        float u=x-g[1],b=profile(g,g[1]);
        part(join(len(u,y)-7.45f,fabsf(z-21)-9,.9f),2,h,tag);
        part(join(len(u,y)-7.8f,fabsf(z-24)-1.04f,.25f),1,h,tag);
        part(join(len(u,y)-5.5f,fabsf(z-10.7f)-1.9f,.64f),5,h,tag);
        part(join(len(u,y)-1.13f,fabsf(z-(b+11)*.5f)-(11-b)*.5f,.4f),4,h,tag);
        part(sqrtf(u*u+y*y+sq(z-b-1))-.98f,6,h,tag);
    }else if(type==2){
        part(cuboid({x,y,z+16},{62,18,2},1.3f),2,h,tag);
        part(cuboid({ax-50.f,y,z+10},{6,11,4},1),3,h,tag);
        part(cylinder(y,ax-50,z+4.2f,11,2.4f),4,h,tag);
        float d=profile(g,x);
        part(cuboid({x,y,z-d},{56,7,1.8f},.52f)*.75f,7,h,tag);
        if(ax<54){
            part(cuboid({remainderf(x,12.5f),y,z-d-2},{1.84f,4.5f,.22f},.1f)*.76f,1,h,tag);
            part(cuboid({remainderf(x,12.5f),y,z-d-2.5f},{.9f,2.9f,.37f},.13f)*.76f,5,h,tag);
        }
    }else{
        float v=z-6.f;
        part(cuboid({x,y,z+15},{36,28,3},1),2,h,tag);
        float r=len(y,v);
        part(cylinder(x,y,v,34,19.2f),7,h,tag);
        float theta=atan2f(v,y);
        part(fmaxf(cylinder(x,y,v,28,22),fabsf(sinf(theta*15))*.95f-.39f),7,h,tag);
        part(cylinder(ax-31,y,v,2.0f,20.2f),3,h,tag);
        part(cylinder(x-34,y,v,2.5f,17),2,h,tag);
        part(cylinder(x-38,y,v,2.5f,11.5f),3,h,tag);
        part(cylinder(x-41,y,v,1.7f,9.2f),1,h,tag);
        part(cylinder(x-50,y,v,10,5),3,h,tag);
        float s=sinf(g[1]),c=cosf(g[1]);
        part(cuboid({x-52,y*c+v*s,v*c-y*s-5},{6,1.5f,.7f},.35f),4,h,tag);
        part(cylinder(x+37,y,v,4,18),2,h,tag);
        part(cuboid({x+6,y,z-29},{13,13,6},1.8f),2,h,tag);
        part(cuboid({x+6,y,z-35},{13.4f,13.4f,1},.7f),7,h,tag);
        part(join(len(fabsf(x+6)-9,ay-9)-1.7f,fabsf(z-36)-.86f,.35f),3,h,tag);
        part(cuboid({x+6,y,z-36.1f},{6.5f,4,.3f},.1f),1,h,tag);
        part(cylinder(x+20,y,z-29,4,4),4,h,tag);
    }
    return h;
}
__device__ float scene(V p,const float*g){int id;return field(p,id,g);}
__device__ V normal(V p,const float *g){
    const V a={.014f,0,0},b={0,.014f,0},c={0,0,.014f};
    return unit({scene(p+a,g)-scene(p-a,g),scene(p+b,g)-scene(p-b,g),scene(p+c,g)-scene(p-c,g)});
}
__device__ float soft(V p,V dir,const float*g){
    float a=1.f,t=.11f;
    for(int i=0;i<23&&t<55;i++){
        V q=p+dir*t;
        if(q.z>36.1f) break;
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
        if(q.z<-18.6f)break;
        float d=scene(q,g);
        if(d<.0025f){hit=true;break;}
        dist+=d*.92f;
    }
    V light=unit({-.63f,.85f,1.15f});
    if(!hit){
        V q=p+dir*((-18.5f-p.z)/dir.z);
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

    int id; field(q,id,g);
    float grain=.9f+.12f*noise(q.x*1.25f,q.y*95.f)+.07f*noise(q.x*90,q.z*12);
    float shine=.09f+.8f*band+.42f*band2+.26f*lobe+.15f*edge;
    V c={.85f,.91f,.99f};
    if(id==2)c={.21f,.32f,.42f};
    if(id==3)c={.70f,.77f,.83f};
    if(id==4)c={.96f,.60f,.16f};
    if(id==5)c={.043f,.066f,.092f};
    if(id==6)c={.80f,.069f,.012f};
    if(id==7)c={.016f,.235f,.29f};
    if(id==1)c={1.f,.49f,.19f};
    V col=(c*br+V{1,1,1}*shine*(id==5?.05f:id==6?.18f:(id==2||id==7)?.26f:.67f))*(grain*ao*(.64f+.36f*sh));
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
        V center={dx,dy,g[2]};
        V b=center+right*((col-w*.5f+(x+.5f)/samples)*width/w)+up*((h*.5f-row-(y+.5f)/samples)*width/w);
        color=color+cast(b+dir*((37.1f-b.z)/dir.z),dir,g);
    }
    color=color*(1.f/(samples*samples));
    pixels[3*i+0]=byte(color.x);
    pixels[3*i+1]=byte(color.y);
    pixels[3*i+2]=byte(color.z);
}
