// D3Q19. Populations store f_i - w_i; the reference density is one.
struct Params { nx:u32, ny:u32, nz:u32, n:u32, wind:f32, drive:f32, tau:f32, z0:f32, dx:f32, sample:u32, init:u32, surface:u32 }
@group(0) @binding(0) var<uniform> p:Params;
@group(0) @binding(1) var<storage,read> mask:array<u32>;
@group(0) @binding(2) var<storage,read> src:array<f32>;
@group(0) @binding(3) var<storage,read_write> dst:array<f32>;
@group(0) @binding(4) var<storage,read_write> stats:array<vec4f>;
@group(0) @binding(5) var<storage,read> links:array<u32>;
const c=array<vec3i,19>(vec3i(0),vec3i(1,0,0),vec3i(-1,0,0),vec3i(0,1,0),vec3i(0,-1,0),vec3i(0,0,1),vec3i(0,0,-1),vec3i(1,1,0),vec3i(-1,-1,0),vec3i(1,-1,0),vec3i(-1,1,0),vec3i(1,0,1),vec3i(-1,0,-1),vec3i(1,0,-1),vec3i(-1,0,1),vec3i(0,1,1),vec3i(0,-1,-1),vec3i(0,1,-1),vec3i(0,-1,1));
const w=array<f32,19>(0.3333333333,0.0555555556,0.0555555556,0.0555555556,0.0555555556,0.0555555556,0.0555555556,0.0277777778,0.0277777778,0.0277777778,0.0277777778,0.0277777778,0.0277777778,0.0277777778,0.0277777778,0.0277777778,0.0277777778,0.0277777778,0.0277777778);
fn index(q:vec3i)->u32{return u32(q.x)+p.nx*(u32(q.y)+p.ny*u32(q.z));}
fn eq(j:u32,dr:f32,u:vec3f)->f32{
 let cu=dot(vec3f(c[j]),u);return w[j]*(dr+(1.+dr)*(3.*cu+4.5*cu*cu-1.5*dot(u,u)));
}
@compute @workgroup_size(128)
fn step(@builtin(global_invocation_id) id:vec3u){
 let i=id.x; if i>=p.n || mask[i]==1u{return;}
 let q=vec3i(vec3u(i%p.nx,(i/p.nx)%p.ny,i/(p.nx*p.ny)));
 let sz=vec3i(vec3u(p.nx,p.ny,p.nz));
 let z=p.z0+f32(q.z)*p.dx;
 let uw=vec3f(0.,select(0.,p.wind,z>0.),0.);
 if p.init!=0u{
  for(var j=0u;j<19u;j++){dst[j*p.n+i]=eq(j,0.,uw);}return;
 }
 // Open pressure boundaries use the nearest interior velocity and ambient density.
 // Exterior inlet/top/sides prescribe freestream. Outflow and cabin use pressure.
 if any(q==vec3i(0)) || any(q==sz-1){
  let near=index(clamp(q,vec3i(1),sz-2));var u=vec3f(0.);var dr=0.;
  for(var j=0u;j<19u;j++){let f=src[j*p.n+near];u+=vec3f(c[j])*f;dr+=f;}
  u/=1.+dr;
  if z>0. && p.wind!=0. && q.y!=sz.y-1 {u=uw;}
  for(var j=0u;j<19u;j++){dst[j*p.n+i]=eq(j,0.,u);}
  if p.sample!=0u{stats[i]+=vec4f(u,0.);}return;
 }
 var dr=0.;var mom=vec3f(0.);
 var diag=vec3f(0.);var off=vec3f(0.);
 for(var j=0u;j<19u;j++){
   let n=index(q-c[j]); var v=src[j*p.n+n];
   var code=0u;
   if p.surface!=0u && j>0u {
     let slot=j-1u;
     code=(links[i*5u+slot/4u]>>(8u*(slot%4u)))&255u;
   }
   if mask[n]==1u || code!=0u {
     let opposite=select(j-1u,j+1u,j%2u==1u);
     let reflected=src[opposite*p.n+i];
     v=reflected;
     if p.surface!=0u {
       if code!=0u && code!=127u {
         // Linear Bouzidi interpolation. q is measured from the fluid centre.
         let distance=f32(code-1u)/252.;
         if distance<0.5 {
           let behind=index(q+c[j]);
           let back=opposite-1u;
           let backwall=(links[i*5u+back/4u]>>(8u*(back%4u)))&255u;
           if mask[behind]!=1u && backwall==0u {
             v=mix(src[opposite*p.n+behind],reflected,2.*distance);
           }
         } else {
           v=mix(src[j*p.n+i],reflected,0.5/distance);
         }
       }
     }
   }
   let e=vec3f(c[j]); dr+=v;mom+=e*v;diag+=e*e*v;off+=e.xyz*e.yzx*v;
 }
 let rho=1.+dr;var force=vec3f(0.);
 if mask[i]==2u{
    let uz=mom.z/rho;
    force.z=p.drive-0.5*1.5*uz*abs(uz);
 }
 let u=(mom+0.5*force)/rho;
 diag-=vec3f(dr/3.)+rho*u*u;off-=rho*u.xyz*u.yzx;
 let norm=sqrt(dot(diag,diag)+2.*dot(off,off));
 let tau=0.5*(p.tau+sqrt(p.tau*p.tau+18.*1.41421356*.16*.16*norm/rho));
 let omega=1./tau;
 for(var j=0u;j<19u;j++){
  let e=vec3f(c[j]);let source=w[j]*(1.-.5*omega)*dot(3.*(e-u)+9.*dot(e,u)*e,force);
  // Regularize unresolved kinetic modes: retain the non-equilibrium stress
  // and first-moment half-force correction required by Guo forcing.
  let qdiag=e*e-vec3f(1./3.);
  let projected=w[j]*(4.5*(dot(qdiag,diag)+2.*dot(e.xyz*e.yzx,off))-1.5*dot(e,force));
  dst[j*p.n+i]=eq(j,dr,u)+(1.-omega)*projected+source;
 }
 if p.sample!=0u{stats[i]+=vec4f(u,dr);}
}
