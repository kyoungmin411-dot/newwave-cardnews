import * as T from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
const cl=x=>Math.max(0,Math.min(1,x)),io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const W=1080,H=760,TH=.27,R=1;let rd,sc,cam,coins=[];
export const COLS=[{x:-2.42,n:4,t:1.0},{x:-.18,n:6,t:2.3},{x:2.4,n:8,t:3.9}],FINAL=6.1;
export function init(cv){
 rd=new T.WebGLRenderer({canvas:cv,antialias:true,alpha:true,preserveDrawingBuffer:true});rd.setPixelRatio(1);rd.setSize(W,H,false);rd.setClearColor(0,0);
 rd.shadowMap.enabled=true;rd.shadowMap.type=T.PCFShadowMap;rd.toneMapping=T.ACESFilmicToneMapping;rd.toneMappingExposure=1.05;
 sc=new T.Scene();const pm=new T.PMREMGenerator(rd);sc.environment=pm.fromScene(new RoomEnvironment(),.04).texture;sc.environmentIntensity=.75;
 cam=new T.PerspectiveCamera(20,W/H,.1,100);
 const k=new T.DirectionalLight(0xffffff,3);k.position.set(-5,9,6);k.castShadow=true;k.shadow.mapSize.set(1024,1024);Object.assign(k.shadow.camera,{left:-6,right:6,top:7,bottom:-4,near:1,far:25});k.shadow.radius=5;k.shadow.bias=-.0006;k.shadow.normalBias=.02;sc.add(k);
 const b=new T.DirectionalLight(0x9db4ff,1);b.position.set(4,4,-7);sc.add(b);
 const pb=new T.Mesh(new RoundedBoxGeometry(7.4,.5,2.7,5,.16),new T.MeshStandardMaterial({color:0x243c83,roughness:.6,metalness:0,envMapIntensity:.35}));pb.position.y=-.25;pb.receiveShadow=true;pb.castShadow=true;sc.add(pb);
 const fl=new T.Mesh(new T.PlaneGeometry(40,40),new T.ShadowMaterial({opacity:.35}));fl.rotation.x=-Math.PI/2;fl.position.y=-.5;fl.receiveShadow=true;sc.add(fl);
 const h=TH/2,pts=[[0,-h+.03],[.8,-h+.03],[.84,-h],[.95,-h],[.99,-h+.035],[1,-h+.05],[1,h-.05],[.99,h-.035],[.95,h],[.84,h],[.8,h-.03],[0,h-.03]].map(p=>new T.Vector2(p[0]*R,p[1]));
 const N=180,g=new T.LatheGeometry(pts,N),p=g.attributes.position;
 for(let i=0;i<=N;i++)if(i%2)for(const j of [5,6]){const q=i*pts.length+j;p.setX(q,p.getX(q)*.968);p.setZ(q,p.getZ(q)*.968);}/* 옆면 톱니 */
 g.computeVertexNormals();
 const gold=new T.MeshPhysicalMaterial({color:0xffc93c,metalness:1,roughness:.27,side:T.DoubleSide});
 const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');x.fillStyle='#000';x.fillRect(0,0,256,256);x.strokeStyle='#fff';x.lineWidth=16;x.lineJoin='round';x.lineCap='round';
 x.beginPath();x.moveTo(62,72);x.lineTo(95,186);x.lineTo(128,84);x.lineTo(161,186);x.lineTo(194,72);x.moveTo(48,112);x.lineTo(208,112);x.moveTo(48,142);x.lineTo(208,142);x.stroke();
 const face=new T.MeshPhysicalMaterial({color:0xffc93c,metalness:1,roughness:.3,bumpMap:new T.CanvasTexture(c),bumpScale:9});
 const dg=new T.CircleGeometry(.79,64);
 COLS.forEach((C,ci)=>{for(let i=0;i<C.n;i++){const G=new T.Group(),m=new T.Mesh(g,gold);m.castShadow=m.receiveShadow=true;G.add(m);
  for(const s of [1,-1]){const d=new T.Mesh(dg,face);d.rotation.x=-s*Math.PI/2;d.position.y=s*(h-.027);d.receiveShadow=true;G.add(d);}
  sc.add(G);const r=n=>{const v=Math.sin((ci*31+i*7+n)*12.9898)*43758.5453;return v-Math.floor(v)-.5;};
  coins.push({G,C,ci,i,last:ci===2&&i===C.n-1,ox:r(1)*.09,oz:r(2)*.09,ry:r(3)*1.2});}});}
export function draw(l){
 for(const o of coins){const y0=TH*(o.i+.5),G=o.G,X=o.C.x+o.ox;
  if(o.last){const s=o.C.t+o.i*.15,u=cl((l-s)/(FINAL-s));G.visible=u>0;const e=1-Math.pow(1-u,2.6),a=(1-e)*Math.PI*5;/* 스피드 램프: 빠르게 돌다 확 느려짐 */
   const lift=Math.abs(Math.sin(a))*R,q=1-io(u);G.position.set(X+q*.35,y0+lift*Math.min(1,(1-e)*9)+q*.12,o.oz);G.rotation.set(a,o.ry,0);G.scale.setScalar(.4+.6*cl(u*7));continue;}
  const s=o.C.t+o.i*.15,u=l-s,D=.34,F=2.75-y0*.75;G.visible=u>=0;let y=0,tilt=0;
  if(u<D){const f=u/D;y=F*(1-f*f);tilt=(1-f)*.45;}
  else{const w=u-D;if(w<.2){const f=w/.2;y=.3*4*f*(1-f);tilt=.1*Math.sin(Math.PI*f);}else if(w<.32){const f=(w-.2)/.12;y=.06*4*f*(1-f);}}
  G.position.set(X,y0+y,o.oz);G.rotation.set(tilt,o.ry,tilt*.6);G.scale.setScalar(.4+.6*cl(u*12));}
 const a=(-5+Math.min(l,10.5)*.95)*Math.PI/180,d=18.7;cam.position.set(.62+Math.sin(a)*d,5.45,Math.cos(a)*d);cam.lookAt(.62,1.62,0);rd.render(sc,cam);}
