// Small modelling kit. Metres, Y up. Every vertex: position, normal, linear colour, surface (rough, metal, kind).
// land, cut and wall belong to the groundwater scene. beam is a sheet of light. gear is always drawn finished.
export const surfaceKind={plain:0,soil:1,screen:2,leaf:3,floor:4,tinted:5,pipe:6,land:7,beam:8,gear:9,cut:10,wall:11};
export const vertexSize=12;
const linear=hex=>[1,3,5].map(i=>(parseInt(hex.slice(i,i+2),16)/255)**2.2);
export const paintOf=(hex,rough=.55,metal=0,kind='plain')=>[...linear(hex),rough,metal,surfaceKind[kind]];
const unit=v=>{const n=Math.hypot(...v)||1;return v.map(x=>x/n);};
const crossOf=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];

// Column-major 4 by 4 matrices.
export const mat={
  id:()=>[1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1],
  mul(a,b){const o=Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o;},
  move:(x,y,z)=>[1,0,0,0, 0,1,0,0, 0,0,1,0, x,y,z,1],
  size:k=>[k,0,0,0, 0,k,0,0, 0,0,k,0, 0,0,0,1],
  turnX(a){const c=Math.cos(a),s=Math.sin(a);return [1,0,0,0, 0,c,s,0, 0,-s,c,0, 0,0,0,1];},
  turnY(a){const c=Math.cos(a),s=Math.sin(a);return [c,0,-s,0, 0,1,0,0, s,0,c,0, 0,0,0,1];},
  turnZ(a){const c=Math.cos(a),s=Math.sin(a);return [c,s,0,0, -s,c,0,0, 0,0,1,0, 0,0,0,1];},
  chain:(...list)=>list.reduce((a,b)=>mat.mul(a,b)),
  look(eye,at,up=[0,1,0]){
    const f=unit(eye.map((v,i)=>v-at[i])),r=unit(crossOf(up,f)),u=crossOf(f,r),d=v=>-(v[0]*eye[0]+v[1]*eye[1]+v[2]*eye[2]);
    return [r[0],u[0],f[0],0, r[1],u[1],f[1],0, r[2],u[2],f[2],0, d(r),d(u),d(f),1];
  },
  lens(fov,aspect,near,far){const k=1/Math.tan(fov/2);return [k/aspect,0,0,0, 0,k,0,0, 0,0,(far+near)/(near-far),-1, 0,0,2*far*near/(near-far),0];},
  flat:(w,h,near,far)=>[1/w,0,0,0, 0,1/h,0,0, 0,0,-2/(far-near),0, 0,0,-(far+near)/(far-near),1],
  point:(m,[x,y,z])=>[0,1,2,3].map(r=>m[r]*x+m[4+r]*y+m[8+r]*z+m[12+r])
};

export class Solid{
  constructor(){this.data=[];this.at=mat.id();}
  // Draw inside a moved frame, then return to the previous one.
  within(frame,fn){const before=this.at;this.at=mat.mul(before,frame);fn(this);this.at=before;return this;}
  vertex(p,n,ink){
    const m=this.at,scale=Math.hypot(m[0],m[1],m[2]);
    const q=mat.point(m,p),k=[0,1,2].map(r=>(m[r]*n[0]+m[4+r]*n[1]+m[8+r]*n[2])/scale);
    this.data.push(q[0],q[1],q[2],k[0],k[1],k[2],...ink);
  }
  tri(a,b,c,na,nb,nc,ink){this.vertex(a,na,ink);this.vertex(b,nb,ink);this.vertex(c,nc,ink);}
  quad(a,b,c,d,na,nb,nc,nd,ink){this.tri(a,b,c,na,nb,nc,ink);this.tri(a,c,d,na,nc,nd,ink);}
  // Stand a closed outline [x,z,nx,nz] up to height h with a rounded bevel b on both rims.
  prism(outline,h,b,ink,steps=3){
    const rings=[];
    for(const top of [0,1])for(let i=0;i<=steps;i++){
      const a=(top?i:i-steps)*Math.PI/2/steps,c=Math.cos(a),s=Math.sin(a),y=(top?h-b:b)+b*s;
      rings.push(outline.map(([x,z,nx,nz])=>[[x-nx*b*(1-c),y,z-nz*b*(1-c)],[nx*c,s,nz*c]]));
    }
    const n=outline.length;
    for(let j=1;j<rings.length;j++)for(let i=0;i<n;i++){
      const [a,na]=rings[j-1][i],[k,nk]=rings[j-1][(i+1)%n],[c,nc]=rings[j][(i+1)%n],[d,nd]=rings[j][i];
      this.quad(a,d,c,k,na,nd,nc,nk,ink);
    }
    for(const [ring,ny] of [[rings[0],-1],[rings.at(-1),1]]){
      const mid=[0,1,2].map(k=>ring.reduce((sum,[p])=>sum+p[k],0)/n),up=[0,ny,0];
      for(let i=0;i<n;i++){
        const a=ring[i][0],k=ring[(i+1)%n][0];
        ny>0?this.tri(mid,k,a,up,up,up,ink):this.tri(mid,a,k,up,up,up,ink);
      }
    }
    return this;
  }
  // Rounded slab, centred on x and z, standing on y=0.
  slab(w,d,h,radius,bevel,ink,corner=7){
    const outline=[];
    for(let q=0;q<4;q++)for(let i=0;i<=corner;i++){
      const a=(q+i/corner)*Math.PI/2,c=Math.cos(a),s=Math.sin(a);
      const sx=q===0||q===3?1:-1,sz=q<2?1:-1;
      outline.push([sx*(w/2-radius)+radius*c,sz*(d/2-radius)+radius*s,c,s]);
    }
    return this.prism(outline,h,bevel,ink);
  }
  box(w,d,h,ink,bevel=Math.min(w,d,h)*.08){return this.slab(w,d,h,bevel*1.01,bevel,ink,2);}
  // Grip ring with n raised ribs.
  ribbed(radius,depth,n,h,bevel,ink){
    const count=n*6,outline=Array.from({length:count},(_,i)=>{
      const a=i/count*2*Math.PI,r=radius-depth*(.5-.5*Math.cos(n*a)),dr=-depth*.5*n*Math.sin(n*a);
      const [nx,nz]=unit([r*Math.cos(a)+dr*Math.sin(a),r*Math.sin(a)-dr*Math.cos(a)]);
      return [r*Math.cos(a),r*Math.sin(a),nx,nz];
    });
    return this.prism(outline,h,bevel,ink,2);
  }
  // Turn a profile [y,r] around the y axis. Edges sharper than 40 degrees stay crisp.
  lathe(profile,ink,sides=40){
    const slopes=profile.slice(1).map(([y,r],i)=>unit([y-profile[i][0],-(r-profile[i][1])]));
    const soft=(a,b)=>a&&b&&a[0]*b[0]+a[1]*b[1]>.766?unit([a[0]+b[0],a[1]+b[1]]):null;
    slopes.forEach((s,i)=>{
      const [y0,r0]=profile[i],[y1,r1]=profile[i+1],n0=soft(slopes[i-1],s)??s,n1=soft(s,slopes[i+1])??s;
      for(let j=0;j<sides;j++){
        const [a,b]=[j,j+1].map(k=>k/sides*2*Math.PI);
        const p=(t,y,r)=>[r*Math.cos(t),y,r*Math.sin(t)],m=(t,n)=>[n[0]*Math.cos(t),n[1],n[0]*Math.sin(t)];
        this.quad(p(a,y0,r0),p(a,y1,r1),p(b,y1,r1),p(b,y0,r0),m(a,n0),m(a,n1),m(b,n1),m(b,n0),ink);
      }
    });
    return this;
  }
  ball(radius,ink,sides=18){
    const n=Math.ceil(sides/2);
    return this.lathe(Array.from({length:n+1},(_,i)=>{const a=(i/n-.5)*Math.PI;return [radius*Math.sin(a),radius*Math.cos(a)];}),ink,sides);
  }
  tube(points,radius,ink,sides=12){
    let side=null;
    const rings=points.map((p,i)=>{
      const a=points[Math.max(0,i-1)],b=points[Math.min(points.length-1,i+1)],along=unit(b.map((v,k)=>v-a[k]));
      const seed=side??(Math.abs(along[1])>.9?[1,0,0]:[0,1,0]);
      const across=unit(crossOf(along,seed)),up=crossOf(across,along);side=up;
      const r=typeof radius==='function'?radius(i/(points.length-1)):radius;
      return Array.from({length:sides},(_,j)=>{
        const t=j/sides*2*Math.PI,n=[0,1,2].map(k=>across[k]*Math.cos(t)+up[k]*Math.sin(t));
        return [p.map((v,k)=>v+n[k]*r),n];
      });
    });
    for(let i=1;i<rings.length;i++)for(let j=0;j<sides;j++){
      const [a,na]=rings[i-1][j],[b,nb]=rings[i-1][(j+1)%sides],[c,nc]=rings[i][(j+1)%sides],[d,nd]=rings[i][j];
      this.quad(a,b,c,d,na,nb,nc,nd,ink);
    }
    for(const end of [0,rings.length-1]){
      const p=points[end],q=points[end?end-1:1],n=unit(p.map((v,k)=>v-q[k]));
      for(let j=0;j<sides;j++)this.tri(p,rings[end][j][0],rings[end][(j+1)%sides][0],n,n,n,ink);
    }
    return this;
  }
  pack(){return new Float32Array(this.data);}
}
// Catmull-Rom curve through the listed points.
export function curveThrough(points,steps=10){
  const out=[],p=i=>points[Math.min(points.length-1,Math.max(0,i))];
  for(let i=0;i<points.length-1;i++)for(let j=0;j<steps;j++){
    const t=j/steps,[a,b,c,d]=[p(i-1),p(i),p(i+1),p(i+2)];
    out.push(b.map((v,k)=>.5*(2*v+(c[k]-a[k])*t+(2*a[k]-5*v+4*c[k]-d[k])*t*t+(3*v-a[k]-3*c[k]+d[k])*t**3)));
  }
  out.push(points.at(-1));
  return out;
}
// Pipe run with rounded corners.
export function elbows(points,radius=.09,steps=8){
  const out=[points[0]];
  for(let i=1;i<points.length-1;i++){
    const p=points[i],toward=q=>{const d=q.map((v,k)=>v-p[k]),n=Math.hypot(...d);return p.map((v,k)=>v+d[k]/n*Math.min(radius,n/2));};
    const a=toward(points[i-1]),b=toward(points[i+1]);
    for(let j=0;j<=steps;j++){const t=j/steps;out.push(p.map((v,k)=>(1-t)**2*a[k]+2*t*(1-t)*v+t*t*b[k]));}
  }
  out.push(points.at(-1));
  return out;
}
