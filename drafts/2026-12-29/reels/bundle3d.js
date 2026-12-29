import * as T from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
/* 지폐 묶음 3D: 묶음 1개 = 10만 원. 가게 1(5개) + 가게 2(5개) = 10개. 가게 2 묶음이 하나씩 가게 1 위로 옮겨 간다 */
const cl=x=>Math.max(0,Math.min(1,x)),io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const W=1080,H=760,TH=.27,BW=2.5,BD=1.2,XA=-2.0,XB=2.0;let rd,sc,cam,bs=[],rod;
export const TA=.9,TB=2.1,HOP=3.6,FINAL=6.1,ROD=1.75;
function cvs(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t;}
export function init(cv){
 rd=new T.WebGLRenderer({canvas:cv,antialias:true,alpha:true,preserveDrawingBuffer:true});rd.setPixelRatio(1);rd.setSize(W,H,false);rd.setClearColor(0,0);
 rd.shadowMap.enabled=true;rd.shadowMap.type=T.PCFShadowMap;rd.toneMapping=T.ACESFilmicToneMapping;rd.toneMappingExposure=.82;
 sc=new T.Scene();sc.environment=new T.PMREMGenerator(rd).fromScene(new RoomEnvironment(),.04).texture;sc.environmentIntensity=.45;
 cam=new T.PerspectiveCamera(20,W/H,.1,100);
 const k=new T.DirectionalLight(0xffffff,2.8);k.position.set(-5,9,6);k.castShadow=true;k.shadow.mapSize.set(1024,1024);Object.assign(k.shadow.camera,{left:-6,right:6,top:7,bottom:-4,near:1,far:25});k.shadow.radius=5;k.shadow.bias=-.0006;k.shadow.normalBias=.02;sc.add(k);
 const b=new T.DirectionalLight(0x9db4ff,1);b.position.set(4,4,-7);sc.add(b);
 const pb=new T.Mesh(new RoundedBoxGeometry(7.6,.5,2.6,5,.16),new T.MeshStandardMaterial({color:0x243c83,roughness:.6,metalness:0,envMapIntensity:.35}));pb.position.y=-.25;pb.receiveShadow=pb.castShadow=true;sc.add(pb);
 const fl=new T.Mesh(new T.PlaneGeometry(40,40),new T.ShadowMaterial({opacity:.35}));fl.rotation.x=-Math.PI/2;fl.position.y=-.5;fl.receiveShadow=true;sc.add(fl);
 const side=cvs(512,64,(x,w,h)=>{x.fillStyle='#e9efe2';x.fillRect(0,0,w,h);for(let i=0;i<13;i++){x.fillStyle=i%3?'#b9c8b0':'#93a88b';x.fillRect(0,3+i*4.8,w,1.6);}});
 const top=cvs(640,308,(x,w,h)=>{x.fillStyle='#9cc79a';x.fillRect(0,0,w,h);x.strokeStyle='#3f7447';x.lineWidth=8;x.strokeRect(22,22,w-44,h-44);x.lineWidth=5;for(const c of [120,520]){x.beginPath();x.arc(c,h/2,62,0,7);x.stroke();x.beginPath();x.arc(c,h/2,44,0,7);x.stroke();}});
 const ms=new T.MeshStandardMaterial({map:side,roughness:.85}),mt=new T.MeshStandardMaterial({map:top,roughness:.75});
 const g=new RoundedBoxGeometry(BW,TH-.012,BD,3,.03),mats=[ms,ms,mt,mt,ms,ms];
 const bg=new RoundedBoxGeometry(.5,TH+.004,BD+.03,3,.03),bm=new T.MeshPhysicalMaterial({color:0xffc93c,roughness:.45,clearcoat:.4});
 const r=n=>{const v=Math.sin(n*12.9898)*43758.5453;return v-Math.floor(v)-.5;};
 for(let j=0;j<2;j++)for(let i=0;i<5;i++){const G=new T.Group(),m=new T.Mesh(g,mats),q=new T.Mesh(bg,bm);for(const z of [m,q])z.castShadow=z.receiveShadow=true;G.add(m,q);sc.add(G);
  bs.push({G,j,i,ox:r(j*31+i*7+1)*.1,oz:r(j*31+i*7+2)*.08,ry:r(j*31+i*7+3)*.09});}
 rod=new T.Mesh(new T.CylinderGeometry(.03,.03,1,16),new T.MeshStandardMaterial({color:0xff6b4a,roughness:.4,emissive:0xff6b4a,emissiveIntensity:.5}));rod.rotation.z=Math.PI/2;sc.add(rod);}
export function draw(l){
 for(const o of bs){const X=(o.j?XB:XA)+o.ox,s=(o.j?TB:TA)+o.i*.15,y0=TH*(o.i+.5),u=l-s,D=.34,F=3-y0*.6,G=o.G;G.visible=u>=0;G.scale.setScalar(.5+.5*cl(u*12));let y=0,t=0;
  if(u<D){const f=u/D;y=F*(1-f*f);t=(1-f)*.3;}else{const w=u-D;if(w<.18){const f=w/.18;y=.16*4*f*(1-f);t=.05*Math.sin(Math.PI*f);}}
  G.position.set(X,y0+y,o.oz);G.rotation.set(t*.4,o.ry,t);
  if(o.j){const n=4-o.i,last=n===4,a=HOP+n*.26,d=last?FINAL-a:.62,p=cl((l-a)/d);if(p<=0)continue;
   const y1=TH*(5+n+.5),e=last?1-Math.pow(1-p,2.6):io(p),x1=XA-o.ox,lift=Math.sin(Math.PI*e)*(last?.95:.7);
   let yy=y0+(y1-y0)*(last?Math.min(1,e*1.5):Math.min(1,e*1.35))+lift;
   if(!last&&l>a+d){const w=(l-a-d)/.16;if(w<1)yy=y1+.06*4*w*(1-w);}
   G.position.set(X+(x1-X)*e,yy,o.oz);G.rotation.set(0,o.ry+(last?(1-e)*Math.PI*4:0),last?0:-Math.sin(Math.PI*e)*.3);}}
 const q=1-Math.pow(1-cl((l-ROD)/.5),3);rod.visible=q>0;rod.scale.y=Math.max(.001,3.1*q);rod.position.set(-3.55+1.55*q,TH*8,BD/2+.1);
 const a=(-4+Math.min(l,10.5)*.7)*Math.PI/180,d=18.7;cam.position.set(Math.sin(a)*d,4.9,Math.cos(a)*d);cam.lookAt(0,1.3,0);rd.render(sc,cam);
 const v=new T.Vector3(-.45,TH*8,BD/2+.1).project(cam);return {x:(v.x+1)/2*W,y:(1-v.y)/2*H,q};}
