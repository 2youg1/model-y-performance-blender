// In camera coordinates (m) with axial depth. Positive Z looks forward.
// Splat both shutter neighbours, preserving fractional coverage at silhouettes.
#include <cmath>
#include <algorithm>
#include <cstdint>
#include <vector>
struct Sample {
    float z=1.e16f;
    float front[4]={},back[4]={};
    inline void add(float d, float w, const uint8_t *color) {
        if (w<.00002f) return;
        if (d<z*.966f) {
            for(int j=0;j<4;++j){back[j]+=front[j];front[j]=0.f;}
        }
        z=std::min(d,z);
        float *plane=d<z*1.035f ? front:back;
        for(int i=0;i<3;i++) plane[i]+=w*color[i];
        plane[3]+=w;
    }
};
extern "C" int reveal(int W, int H, const uint8_t *a, const float *za, const float *A,
                      const uint8_t *b, const float *zb, const float *B,
                      float t, uint8_t *dst, uint8_t *holes, float *zbuf,
                      const float *surfA, const float *surfB) {
    std::vector<Sample> frame(W*H);
    for (int side=0;side<2;++side){
        const float *m=side?B:A,*depth=side?zb:za;
        const uint8_t *rgb=side?b:a;
        float gain=side?t:1.f-t;
        if(gain<1.e-6f) continue;
        for(int y=0;y<H;++y){
            const float sx=m[1]*y+m[2], sy=m[5]*y+m[6], sz=m[9]*y+m[10];
            for(int x=0;x<W;++x){
                int k=y*W+x;
                float z=depth[k],d=(sz+m[8]*x)*z+m[11];
                if(!(d>.002f))continue;
                float u=((sx+m[0]*x)*z+m[3])/d,v=((sy+m[4]*x)*z+m[7])/d;
                if (!(u>-.999f&&v>-.999f&&u<W&&v<H))continue;
                int i=int(std::floor(u)),j=int(std::floor(v));
                float fu=u-i,fv=v-j;
                // Normalise for magnification on locally front-facing material.
                const float zoom=m[0]*m[5]*z*z/(d*d);
                float w=gain*std::clamp(zoom,.38f,2.25f);
                // The window and the seat project at different distances,
                // but both are visible through the same physical aperture.
                // Use the first-hit glass for coverage against the pillar.
                if (surfA) d=(sz+m[8]*x)*(side?surfB:surfA)[k]+m[11];
                int r=j*W+i;
                const uint8_t *p=rgb+3*k;
                // Depth behind a specular window can change substantially
                // between adjacent rays. A normalized quadratic footprint
                // prevents subpixel zippering along the lower window trim.
                if(surfA && z-(side?surfB:surfA)[k]>.003f) {
                    int cx=int(std::floor(u+.5f)),cy=int(std::floor(v+.5f));
                    float x0=u-cx,y0=v-cy;
                    float wx[3]={.5f*(.5f-x0)*(.5f-x0),.75f-x0*x0,.5f*(.5f+x0)*(.5f+x0)};
                    float wy[3]={.5f*(.5f-y0)*(.5f-y0),.75f-y0*y0,.5f*(.5f+y0)*(.5f+y0)};
                    for(int dj=-1;dj<=1;++dj)if(cy+dj>=0 && cy+dj<H)
                        for(int di=-1;di<=1;++di)if(cx+di>=0 && cx+di<W)
                            frame[(cy+dj)*W+cx+di].add(d,w*wx[di+1]*wy[dj+1],p);
                    continue;
                }
                if(j>=0){
                    if(i>=0) frame[r].add(d,w*(1.f-fu)*(1.f-fv),p);
                    if(i<W-1)frame[r+1].add(d,w*fu*(1.f-fv),p);
                }
                if(j<H-1){
                    if(i>=0) frame[r+W].add(d,w*(1.f-fu)*fv,p);
                    if(i<W-1)frame[r+W+1].add(d,w*fu*fv,p);
                }
            }
        }
    }
    int count=0;
    for(int k=0;k<W*H;++k){
        const auto &s=frame[k]; zbuf[k]=s.z; float wf=s.front[3],wb=s.back[3];
        if (wf+wb<.0002f) {holes[k]=255;++count;continue;}
        float mult=std::min(1.f,std::max(0.f,.87f-wf)/(wb+.000001f));
        float norm=1.f/(wf+wb*mult);
        for(int i=0;i<3;++i)dst[k*3+i]=uint8_t((s.front[i]+s.back[i]*mult)*norm+.5f);
    }
    return count;
}

// Centred finite shutter over the local camera velocity. Never crosses a cut.
extern "C" void shutter(int W,int H,const uint8_t* rgb,const float* depth,
                        const float* m,float open,uint8_t* dst) {
    for(int y=0;y<H;++y)for(int x=0;x<W;++x){
        int k=y*W+x;
        float z=depth[k],d=(m[8]*x+m[9]*y+m[10])*z+m[11];
        float u=(((m[0]*x+m[1]*y+m[2])*z+m[3])/d-x)*open;
        float v=(((m[4]*x+m[5]*y+m[6])*z+m[7])/d-y)*open;
        float len2=u*u+v*v;
        if(len2<.64f||z>100.f||d<=0.f||!(z>.005f)){
            for(int c=0;c<3;++c)dst[3*k+c]=rgb[3*k+c];
            continue;
        }
        // Maintain legibility during the fast cabin moves.
        if(len2>6.25f){float scale=2.5f/std::sqrt(len2); u*=scale; v*=scale; len2=6.25f;}
        int n=len2<5.f?3:len2<18.f?5:7;
        float total[3]={};
        for(int j=0;j<n;++j){
            float t=(j+.5f)/n-.5f;
            float a=std::clamp(x+u*t,0.f,W-1.01f),b=std::clamp(y+v*t,0.f,H-1.01f);
            int i=int(a),q=int(b),r=(q*W+i)*3;
            a-=i;b-=q;
            for(int c=0;c<3;++c){
                const uint8_t *s=rgb+r+c;
                total[c]+=((1-a)*s[0]+a*s[3])*(1-b)+((1-a)*s[3*W]+a*s[3*W+3])*b;
            }
        }
        for(int c=0;c<3;++c)dst[3*k+c]=uint8_t(total[c]/n+.5f);
    }
}
