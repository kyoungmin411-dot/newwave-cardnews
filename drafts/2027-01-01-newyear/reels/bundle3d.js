import * as T from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
/* 서류철 3D: 서류철 1개 = 신고 1번. 위 선반 1개(1년에 한 번), 아래 선반 12개(매달) */
const cl=x=>Math.max(0,Math.min(1,x)),io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const W=1080,H=760,BW=.5,BH=1.5,BD=1.1,ST=.545,Y1=2.35;let rd,sc,cam,bs=[];
export const TA=.9,TB=2.0,GAP=.17,FINAL=4.9;
function cvs(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t;}
export function init(cv){
 rd=new T.WebGLRenderer({canvas:cv,antialias:true,alpha:true,preserveDrawingBuffer:true});rd.setPixelRatio(1);rd.setSize(W,H,false);rd.setClearColor(0,0);
 rd.shadowMap.enabled=true;rd.shadowMap.type=T.PCFShadowMap;rd.toneMapping=T.ACESFilmicToneMapping;rd.toneMappingExposure=.9;
 sc=new T.Scene();sc.environment=new T.PMREMGenerator(rd).fromScene(new RoomEnvironment(),.04).texture;sc.environmentIntensity=.5;
 cam=new T.PerspectiveCamera(20,W/H,.1,100);
 const k=new T.DirectionalLight(0xffffff,2.7);k.position.set(-5,8,9);k.castShadow=true;k.shadow.mapSize.set(1024,1024);Object.assign(k.shadow.camera,{left:-6,right:6,top:6,bottom:-4,near:1,far:28});k.shadow.radius=5;k.shadow.bias=-.0006;k.shadow.normalBias=.02;sc.add(k);
 const b=new T.DirectionalLight(0x9db4ff,1);b.position.set(4,4,-7);sc.add(b);
 const wm=new T.MeshStandardMaterial({color:0x243c83,roughness:.6,envMapIntensity:.4}),sg=new RoundedBoxGeometry(6.9,.2,1.6,4,.07);
 for(const y of [-.1,Y1-.1]){const m=new T.Mesh(sg,wm);m.position.y=y;m.castShadow=m.receiveShadow=true;sc.add(m);}
 const g=new RoundedBoxGeometry(BW,BH,BD,3,.045),ring=new T.TorusGeometry(.085,.022,10,24),rm=new T.MeshPhysicalMaterial({color:0xd9dde6,metalness:1,roughness:.27});
 for(let j=0;j<2;j++)for(let i=0;i<(j?12:1);i++){const last=j&&i===11,c=j?(last?'#ffc93c':i%2?'#8fa5e6':'#ece5d6'):'#8fa5e6',G=new T.Group();
  const sp=cvs(128,384,(x,w,h)=>{x.fillStyle=c;x.fillRect(0,0,w,h);x.fillStyle='#fff';x.fillRect(12,48,w-24,150);x.fillStyle='#1a1f2b';x.textAlign='center';x.font='900 62px "Noto Sans CJK KR"';x.fillText(j?String(i+1):'1',w/2,116);x.font='900 50px "Noto Sans CJK KR"';x.fillText(j?'월':'년',w/2,176);});
  const p=new T.MeshStandardMaterial({color:c,roughness:.75}),f=new T.MeshStandardMaterial({map:sp,roughness:.7});
  const m=new T.Mesh(g,[p,p,p,p,f,p]),r=new T.Mesh(ring,rm);r.position.set(0,-.42,BD/2+.005);G.add(m,r);
  G.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true;});sc.add(G);bs.push({G,j,i,last});}}
export function draw(l){
 for(const o of bs){const X=-3+o.i*ST,Y=(o.j?0:Y1)+BH/2,s=(o.j?TB:TA)+o.i*GAP,G=o.G,d=o.last?FINAL-s:.5,p=cl((l-s)/d);G.visible=l>=s;if(l<s)continue;
  const e=o.last?1-Math.pow(1-p,2.8):io(p),w=l-s-d;let z=(1-e)*2.1,y=Math.sin(Math.PI*Math.min(1,e))*.18+(1-e)*.25,rx=-(1-e)*.35;
  if(w>0){const q=Math.exp(-9*w);z+=-.1*q*Math.sin(17*w);rx+=.05*q*Math.sin(17*w);y+=.05*q*Math.abs(Math.sin(15*w));}
  G.scale.setScalar(.5+.5*cl((l-s)*9));G.position.set(X,Y+y,z);G.rotation.set(rx,o.last?(1-e)*Math.PI*4:0,0);}
 const a=(8-Math.min(l,10.5)*1.1)*Math.PI/180,D=15.9;cam.position.set(Math.sin(a)*D,3.5,Math.cos(a)*D);cam.lookAt(0,1.75,0);rd.render(sc,cam);}
