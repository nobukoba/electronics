/* Yee grid, fields stored as E*h and eta0*H*h. Lossy outer sponge.
   C contiguous (x,y,z). Seven disjoint resistive lumped ports. */
#ifdef _WIN32
__declspec(dllexport)
#endif
void scatter(float *restrict a,const float *restrict c,const float *restrict weight,
           int nx,int ny,int nz,int steps,const float *restrict pulse,
           const int *restrict pos,int count,float *restrict log,int drive){
    const int plane=ny*nz,n=nx*plane;
    const float dt=.54f;
    float *ex=a,*ey=a+n,*ez=a+2*n,*hx=a+3*n,*hy=a+4*n,*hz=a+5*n;
    const float *wx=c,*wy=c+n,*wz=c+2*n,*d=c+3*n;
    const int *index=pos+8;
    double k[7]={0},prev[7]={0};
    for(int p=0;p<7;p++)for(int l=pos[p];l<pos[p+1];l++)
        k[p]+=376.730313*c[index[l]]*weight[l]*weight[l];
    for(int t=0;t<steps;t++){
        for(int i=0;i<nx-1;i++)for(int j=0;j<ny-1;j++){
            int b=i*plane+j*nz;
            for(int l=b;l<b+nz-1;l++){
                hx[l]=d[l]*(hx[l]+dt*(ey[l+1]-ey[l]-ez[l+nz]+ez[l]));
                hy[l]=d[l]*(hy[l]+dt*(ez[l+plane]-ez[l]-ex[l+1]+ex[l]));
                hz[l]=d[l]*(hz[l]+dt*(ex[l+nz]-ex[l]-ey[l+plane]+ey[l]));
            }
        }
        for(int i=1;i<nx-1;i++)for(int j=1;j<ny-1;j++){
            int b=i*plane+j*nz;
            for(int l=b+1;l<b+nz-1;l++){
                ex[l]=d[l]*(ex[l]+wx[l]*(hz[l]-hz[l-nz]-hy[l]+hy[l-1]));
                ey[l]=d[l]*(ey[l]+wy[l]*(hx[l]-hx[l-1]-hz[l]+hz[l-plane]));
                ez[l]=d[l]*(ez[l]+wz[l]*(hy[l]-hy[l-plane]-hx[l]+hx[l-nz]));
            }
        }

        // Port voltage and impressed current use dual weights. 50 ohm
        // Thevenin source, trapezoidal E at the H half step.
        for(int p=0;p<7;p++){
            double v=0;
            for(int l=pos[p];l<pos[p+1];l++) v+=a[index[l]]*weight[l];
            double vs=p==drive ? pulse[t] : 0;
            double current=(vs-.5*(prev[p]+v))/(50+.5*k[p]);
            v=0;
            for(int l=pos[p];l<pos[p+1];l++){
                int i=index[l];
                a[i]+=376.730313*c[i]*weight[l]*current;
                v+=a[i]*weight[l];
            }
            log[7*t+p]=.5*(prev[p]+v);
            prev[p]=v;
        }
    }
}
