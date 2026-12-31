/* Yee grid, fields stored as E*h and eta0*H*h. Lossy outer sponge.
   C contiguous (x,y,z). Fixed tangential source at x=0 in coax. */
#ifdef _WIN32
__declspec(dllexport)
#endif
void whole(float *restrict a,const float *restrict c,const float *restrict src,
           int nx,int ny,int nz,int steps,const float *restrict pulse,
           const int *restrict pos,int count,float *restrict log,float *restrict peak){
    const int plane=ny*nz,n=nx*plane;
    const float dt=.54f;
    float *ex=a,*ey=a+n,*ez=a+2*n,*hx=a+3*n,*hy=a+4*n,*hz=a+5*n;
    const float *wx=c,*wy=c+n,*wz=c+2*n,*d=c+3*n;
    for(int t=0;t<steps;t++){
        for(int j=0;j<plane;j++){
            ey[j]=src[j]*pulse[t];ez[j]=src[j+plane]*pulse[t];
        }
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
        for(int j=0;j<count;j++){
            float sum=0;
            for(int l=pos[2*j];l<pos[2*j+1];l+=nz)sum+=ey[l];
            log[t*count+j]=sum;
        }
        for(int j=0;j<plane;j+=nz){
            int l=pos[0]%plane%nz+j;
            for(int i=0;i<nx;i++,l+=plane){
                float v=ex[l]*ex[l]+ey[l]*ey[l]+ez[l]*ez[l];
                if(v>peak[i*ny+j/nz])peak[i*ny+j/nz]=v;
            }
        }
    }
}
