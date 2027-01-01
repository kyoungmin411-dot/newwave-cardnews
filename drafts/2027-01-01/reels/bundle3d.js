import * as T from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
/* 상가 건물 3D: 1층 = 1년. 왼쪽 2층(첫 계약 2년 예시), 오른쪽 10층(첫 계약 포함 최대 10년) */
const cl=x=>Math.max(0,Math.min(1,x));
const W=1080,H=760,FH=.5,FW=1.9,FD=1.5,XA=-2.35,XB=1.95;let rd,sc,cam,fs=[];
export const TA=.9,TB=1.7,GAP=.2,FINAL=4.4;
function cvs(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t;}
export function init(cv){
 rd=new T.WebGLRenderer({canvas:cv,antialias:true,alpha:true,preserveDrawingBuffer:true});rd.setPixelRatio(1);rd.setSize(W,H,false);rd.setClearColor(0,0);
 rd.shadowMap.enabled=true;rd.shadowMap.type=T.PCFShadowMap;rd.toneMapping=T.ACESFilmicToneMapping;rd.toneMappingExposure=.85;
 sc=new T.Scene();sc.environment=new T.PMREMGenerator(rd).fromScene(new RoomEnvironment(),.04).texture;sc.environmentIntensity=.5;
 cam=new T.PerspectiveCamera(20,W/H,.1,100);
 const k=new T.DirectionalLight(0xffffff,2.8);k.position.set(-5,9,7);k.castShadow=true;k.shadow.mapSize.set(1024,1024);Object.assign(k.shadow.camera,{left:-6,right:6,top:8,bottom:-4,near:1,far:28});k.shadow.radius=5;k.shadow.bias=-.0006;k.shadow.normalBias=.02;sc.add(k);
 const b=new T.DirectionalLight(0x9db4ff,1);b.position.set(4,4,-7);sc.add(b);
 const pb=new T.Mesh(new RoundedBoxGeometry(8,.4,2.6,5,.14),new T.MeshStandardMaterial({color:0x243c83,roughness:.6,envMapIntensity:.35}));pb.position.y=-.2;pb.receiveShadow=pb.castShadow=true;sc.add(pb);
 const fl=new T.Mesh(new T.PlaneGeometry(40,40),new T.ShadowMaterial({opacity:.35}));fl.rotation.x=-Math.PI/2;fl.position.y=-.4;fl.receiveShadow=true;sc.add(fl);
 const wall=(c,n)=>cvs(n*128,128,(x,w,h)=>{x.fillStyle=c;x.fillRect(0,0,w,h);x.fillStyle='rgba(26,31,43,.16)';x.fillRect(0,h-9,w,9);for(let i=0;i<n;i++){const u=i*128+22;x.fillStyle='#fff';x.fillRect(u-5,23,94,76);x.fillStyle='#33466f';x.fillRect(u,28,84,66);x.fillStyle='#7f9bd6';x.fillRect(u,28,40,66);x.fillStyle='#fff';x.fillRect(u+39,28,6,66);}});
 const shop=cvs(512,128,(x,w,h)=>{x.fillStyle='#5b6fae';x.fillRect(0,0,w,h);x.fillStyle='#fff3cf';x.fillRect(28,44,270,70);x.fillStyle='#5b6fae';x.fillRect(158,44,8,70);x.fillStyle='#1a1f2b';x.fillRect(340,36,120,92);x.fillStyle='#ffe6a0';x.fillRect(352,46,96,82);x.fillStyle='#1a1f2b';x.fillRect(432,84,8,20);});
 const g=new RoundedBoxGeometry(FW,FH-.014,FD,3,.035);
 const M=(c,f)=>{const p=new T.MeshStandardMaterial({color:c,roughness:.8}),s=new T.MeshStandardMaterial({map:wall(c,3),roughness:.7}),fr=new T.MeshStandardMaterial({map:f||wall(c,4),roughness:.7});return [s,s,p,p,fr,p];};
 const A=M('#8fa5e6'),S=M('#8fa5e6',shop),C=M('#ece5d6'),Y=M('#ffc93c');
 const str=cvs(512,64,(x,w,h)=>{for(let i=0;i<10;i++){x.fillStyle=i%2?'#fff':'#ffc93c';x.fillRect(i*51.2,0,52,h);}});
 const ag=new RoundedBoxGeometry(FW+.06,.05,.42,2,.02),am=new T.MeshStandardMaterial({map:str,roughness:.8});
 for(let j=0;j<2;j++)for(let i=0;i<(j?10:2);i++){const G=new T.Group(),m=new T.Mesh(g,i===0?S:i===1?A:i===9?Y:C);G.add(m);
  if(i===0){const a=new T.Mesh(ag,am);a.position.set(0,.13,FD/2+.16);a.rotation.x=.42;G.add(a);}
  if(i===9){const r=new T.Mesh(new RoundedBoxGeometry(.6,.2,.5,3,.03),new T.MeshStandardMaterial({color:0xffc93c,roughness:.5}));r.position.set(.35,FH/2+.09,-.2);G.add(r);}
  G.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true;});sc.add(G);fs.push({G,j,i});}}
export function draw(l){
 for(const o of fs){const X=o.j?XB:XA,s=(o.j?TB:TA)+o.i*GAP,y0=FH*(o.i+.5),G=o.G;let u=l-s;
  if(o.j&&o.i===9){const a=s+.05,p=cl((l-a)/(FINAL-a)),e=1-Math.pow(1-p,2.6);G.visible=p>0;G.scale.setScalar(.45+.55*cl(p*4));
   const w=l-FINAL,sq=w>0?1-.1*Math.exp(-9*w)*Math.cos(16*w):1;if(w>0)G.scale.set(2-sq,sq,2-sq);
   G.position.set(X-(1-e)*1.5,y0+Math.sin(Math.PI*(1-(1-e)*.5))*0+(1-e)*.55,(1-e)*.9);G.rotation.set(0,(1-e)*Math.PI*4,(1-e)*.12);continue;}
  const D=.32,F=Math.min(2.4,5.6-y0);G.visible=u>=0;const q=cl(u*12);let y=0,t=0,sy=1;
  if(u<D){const f=cl(u/D);y=F*(1-f*f);t=(1-f)*.16*(o.i%2?1:-1);}else{const w=u-D;if(w<.18){const f=w/.18;y=.12*4*f*(1-f);}sy=1-.09*Math.exp(-14*w)*Math.cos(20*w);}
  G.scale.set((.5+.5*q)*(2-sy),(.5+.5*q)*sy,(.5+.5*q)*(2-sy));G.position.set(X,y0+y,0);G.rotation.set(0,0,t);}
 const a=(-13+Math.min(l,10.5)*1.1)*Math.PI/180,d=19.4;cam.position.set(Math.sin(a)*d,5.2,Math.cos(a)*d);cam.lookAt(0,2.55,0);rd.render(sc,cam);}
