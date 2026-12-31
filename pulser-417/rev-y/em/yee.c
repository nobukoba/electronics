/* 3-D Yee grid, dx=dy=dz. H stored as H*eta0. E on edges, H on faces.
   x: line, y: transverse, z: normal, source at x=0, PEC outer walls.
   Use results before the first return from far end. */
#ifdef _WIN32
__declspec(dllexport)
#endif
void pulse(float *a, int nx, int ny, int nz, int nt, int top, int bottom,
           int s, int g, int x1, int x2, float er, float *src, double *out) {
    int n=nx*ny*nz, dx=ny*nz, dy=nz, cy=ny/2;
    float *ex=a,*ey=a+n,*ez=a+2*n,*hx=a+3*n,*hy=a+4*n,*hz=a+5*n;
    float *w=a+6*n,*v=a+7*n,*u=a+8*n;
    const float dt=.55f;
    for(int i=1;i<nx-1;i++) for(int j=1;j<ny-1;j++) for(int k=1;k<nz-1;k++) {
        int p=i*dx+j*dy+k;
        int r=j>cy?j-cy:cy-j, b=j>=cy?j-cy:cy-j-1;
        int plane=k==bottom;
        float c=k==top||plane?2/(1+er):k<top&&k>bottom?1/er:1;
        w[p]=plane||(k==top&&(r<=s||r>=g))?0:dt*c;
        v[p]=plane||(k==top&&(b<s||b>=g))?0:dt*c;
        u[p]=dt*(k>=bottom&&k<top?1/er:1);
    }
    for(int t=0;t<nt;t++){
        for(int j=cy-s;j<=cy+s;j++) for(int k=bottom;k<top;k++)
            ez[j*dy+k]=src[t]/(top-bottom);
        for(int j=cy-g;j<cy+g;j++) if(j<cy-s||j>=cy+s)
            ey[j*dy+top]=(j<cy?1:-1)*src[t]/(g-s);
        for(int i=0;i<nx-1;i++)for(int j=0;j<ny-1;j++){
            int p=i*dx+j*dy;
            for(int l=p;l<p+nz-1;l++){
                hx[l]+=dt*(ey[l+1]-ey[l]-ez[l+dy]+ez[l]);
                hy[l]+=dt*(ez[l+dx]-ez[l]-ex[l+1]+ex[l]);
                hz[l]+=dt*(ex[l+dy]-ex[l]-ey[l+dx]+ey[l]);
            }
        }
        for(int l=dx;l<n-dx;l++){
            ex[l]+=w[l]*(hz[l]-hz[l-dy]-hy[l]+hy[l-1]);
            ey[l]+=v[l]*(hx[l]-hx[l-1]-hz[l]+hz[l-dx]);
            ez[l]+=u[l]*(hy[l]-hy[l-dx]-hx[l]+hx[l-dy]);
        }
        for(int m=0;m<2;m++){
            int i=m?x2:x1,p=i*dx+cy*dy+top;
            double voltage=0,current=0;
            for(int j=s;j<g;j++)voltage+=.5*(ey[p+j*dy]-ey[p-(j+1)*dy]);
            for(int j=-s;j<=s;j++)current+=hy[p+j*dy]-hy[p+j*dy-1];
            current+=hz[p-(s+1)*dy]-hz[p+s*dy];
            out[4*t+2*m]=-voltage;
            out[4*t+2*m+1]=current/376.730313;
        }
    }
}