/* New independent fictional 3D scene for held YouTube continuation.
 * Original geometry/materials; no frozen private code, external imagery, audio or provider.
 * Coordinate system is Y-up. Renderer is a genuine WebGL scene.
 */
import * as THREE from 'three';
import {RoundedBoxGeometry} from '/rounded.js';

const width=1280,height=720,fps=24,duration=60;
const scene=new THREE.Scene(), camera=new THREE.PerspectiveCamera(43,width/height,.06,65);
const renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'low-power'});
renderer.setSize(width,height);renderer.setPixelRatio(1);renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.1;
renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);
const n=new THREE.Color('#0d1a30'), dawnColor=new THREE.Color('#c7b6a1');
scene.background=n.clone();scene.fog=new THREE.FogExp2(n,.032);
const hemi=new THREE.HemisphereLight('#a0c0ff','#574035',1.06);scene.add(hemi);
const moon=new THREE.DirectionalLight('#91b6ff',2.25);moon.position.set(-4,7,5);moon.target.position.set(0,0,2);
moon.castShadow=true;moon.shadow.mapSize.set(1024,1024);
Object.assign(moon.shadow.camera,{left:-9,right:9,top:10,bottom:-10,near:.1,far:24});
moon.shadow.normalBias=.025;moon.shadow.bias=-.0002;scene.add(moon,moon.target);
const warmLights=[];
const V=(x,y,z)=>new THREE.Vector3(x,y,z), clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const sm=x=>{x=clamp(x,0,1);return x*x*(3-2*x)};
const blend=(a,b,t)=>a+(b-a)*t;
let rng=20270102;const random=()=>{rng=(Math.imul(rng,1664525)+1013904223)>>>0;return rng/4294967296};
const mat=(c,r=.74,metal=0,emissive=null,ei=1)=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:metal,...(emissive?{emissive,emissiveIntensity:ei}:{})});
const earth=mat('#554638',.94),roadMat=mat('#806b53',.94),wall=mat('#bd8753'),lime=mat('#a7aaa0'),roof=mat('#63392e'),tile=mat('#91553a'),
wood=mat('#463026'),trim=mat('#6d4734'),metal=mat('#36393d',.43,.65),brass=mat('#c39346',.35,.66),leaf=mat('#233f31'),leaf2=mat('#334d36'),
skin=mat('#b7774f',.66),hair=mat('#2a201d',.88),cotton=mat('#d9c68b',.84),seam=mat('#c1a773'),teal=mat('#1e5c57'),scarf=mat('#a14c3c'),
shoe=mat('#483227'),white=mat('#eee3c7'),pupil=mat('#34211d'),lips=mat('#794335'),
lightglass=mat('#e5ba60',.52,0,'#ffb333',.7),
darkGlass=mat('#332a25',.82),footMat=mat('#443428',.81),puddleMat=mat('#43637b',.2,.18),potMat=mat('#a05e3f'),
sari=mat('#6b665e',.82),sariEdge=mat('#914f36');
const sphereGeo=new THREE.SphereGeometry(1,18,12),capsules=new Map(),boxGeos=new Map();
function mesh(geo,m,parent=scene,x=0,y=0,z=0,cast=true,receive=true){
 const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);o.castShadow=cast;o.receiveShadow=receive;parent.add(o);return o;
}
function rounded(parent,x,y,z,sx,sy,sz,m,r=.02,cast=true){
 const key=[sx,sy,sz,r].join('/');if(!boxGeos.has(key))boxGeos.set(key,new RoundedBoxGeometry(sx,sy,sz,2,Math.min(r,sx/4,sy/4,sz/4)));
 return mesh(boxGeos.get(key),m,parent,x,y,z,cast);
}
function ell(parent,x,y,z,sx,sy,sz,m,cast=true){
 const o=mesh(sphereGeo,m,parent,x,y,z,cast);o.scale.set(sx,sy,sz);return o;
}
function capsule(parent,x,y,z,r,span,m,scale=[1,1,1]){
 const k=[r,span].join('/');if(!capsules.has(k))capsules.set(k,new THREE.CapsuleGeometry(r,span,5,12));
 const o=mesh(capsules.get(k),m,parent,x,y,z);o.scale.set(...scale);return o;
}
function group(parent,x=0,y=0,z=0){const g=new THREE.Group();g.position.set(x,y,z);parent.add(g);return g;}
function pole(parent,a,b,r,m,rTop=r){
 const v=new THREE.Vector3().subVectors(b,a);const o=mesh(new THREE.CylinderGeometry(rTop,r,v.length(),10),m,parent);
 o.position.copy(a).add(b).multiplyScalar(.5);o.quaternion.setFromUnitVectors(V(0,1,0),v.normalize());return o;
}
function disk(parent,x,y,z,rx,rz,m,angle=0){
 const o=mesh(new THREE.CircleGeometry(1,30),m,parent,x,y,z,false);
 o.rotation.x=-Math.PI/2;o.rotation.z=angle;o.scale.set(rx,rz,1);return o;
}
function lamp(parent,x,y,z,strength,maxDistance){
 const l=new THREE.PointLight('#ffc17b',strength,maxDistance,2);l.position.set(x,y,z);parent.add(l);warmLights.push([l,strength]);return l;
}
// Original procedural texture (no remote assets). Subtle worn dirt microdetail rather than large cracks.
const texCanvas=document.createElement('canvas');texCanvas.width=texCanvas.height=128;const ctx=texCanvas.getContext('2d');
ctx.fillStyle='#817365';ctx.fillRect(0,0,128,128);
for(let k=0;k<4500;k++){const g=84+Math.floor(random()*70);ctx.fillStyle='rgba('+g+','+g+','+g+',.20)';ctx.fillRect(Math.floor(random()*128),Math.floor(random()*128),1,1)}
const dirtTex=new THREE.CanvasTexture(texCanvas);dirtTex.colorSpace=THREE.SRGBColorSpace;dirtTex.wrapS=dirtTex.wrapT=THREE.RepeatWrapping;dirtTex.repeat.set(12,20);roadMat.map=dirtTex;roadMat.color.set('#d0b79a');
rounded(scene,0,-.16,4,28,.28,32,earth,.025,false);
rounded(scene,0,-.025,3.5,4.5,.06,20,roadMat,.022,false);
for(const [x,z,a,b] of [[-.8,-.9,.52,.2],[1.25,3.1,.7,.26],[-.75,5.8,.6,.22],[.7,8.4,.4,.17]])disk(scene,x,.012,z,a,b,puddleMat,.18);
function cottage(x,z,face,plaster,openable=false){
 const own=group(scene,x,0,z);own.rotation.y=face*Math.PI/2;
 // local front is +Z. Front wall is constructed around a real doorway and window aperture.
 const w=3.55,depth=3.5,h=2.46,front=depth/2;
 rounded(own,0,h/2,-depth/2,w,h,.14,plaster,.025);
 for(const i of [-1,1])rounded(own,i*w/2,h/2,0,.13,h,depth,plaster,.025);
 const d=-.68,win=.80,dw=.83,ww=.86;
 const ranges=[[-w/2,d-dw/2],[d+dw/2,win-ww/2],[win+ww/2,w/2]];
 for(const [a,b] of ranges)rounded(own,(a+b)/2,h/2,front,b-a,h,.16,plaster,.022);
 rounded(own,d,2.21,front,dw,.49,.16,plaster,.015);
 rounded(own,win,.50,front,ww,1.0,.16,plaster,.015);rounded(own,win,2.11,front,ww,.70,.16,plaster,.015);
 rounded(own,0,.04,0,w,.08,depth,trim,.015,false);
 // Gabled roof with independent slats and ridge, warm walls.
 const g=new THREE.Shape();g.moveTo(-w/2-.2,0);g.lineTo(w/2+.2,0);g.lineTo(0,.92);g.closePath();
 const roofGeo=new THREE.ExtrudeGeometry(g,{depth:depth+.28,bevelEnabled:false});roofGeo.translate(0,0,-depth/2-.14);
 mesh(roofGeo,roof,own,0,h,0,true);
 for(const i of [-1,1]){
  const slant=rounded(own,i*w/4,h+.46,0,2.14,.065,depth+.37,tile,.022);
  slant.rotation.z=-i*Math.atan2(.92,w/2+.16);
  for(let k=0;k<8;k++){
   const z0=-depth/2-.08+k*(depth+.16)/7;
   pole(own,V(0,h+.97,z0),V(i*(w/2+.18),h+.03,z0),.034,tile);
  }
 }
 pole(own,V(0,h+.98,-depth/2-.21),V(0,h+.98,depth/2+.21),.058,tile);
 for(const side of [-1,1])rounded(own,d+side*.46,.94,front+.04,.10,1.89,.12,trim,.026);
 rounded(own,d,1.91,front+.04,.99,.11,.16,trim,.025);
 rounded(own,d,.075,front+.28,1.08,.15,.64,potMat,.04);
 const hinge=group(own,d-.40,.12,front+.031);
 rounded(hinge,.40,.82,0,.80,1.64,.09,wood,.02);
 for(const x0 of [.22,.56])rounded(hinge,x0,.82,.052,.042,1.55,.03,trim,.009);
 for(const y0 of [.16,1.47])rounded(hinge,.40,y0,.055,.73,.10,.04,trim,.012);
 rounded(hinge,.70,.87,.079,.13,.034,.048,brass,.013);
 rounded(own,win,1.39,front-.028,.78,.63,.06,lightglass,.02,false);
 for(const a of [-1,0,1])rounded(own,win+a*.26,1.39,front+.05,.046,.65,.044,wood,.006,false);
 rounded(own,win,1.39,front+.054,.82,.044,.041,wood,.008,false);
 rounded(own,win,1.74,front+.05,.93,.10,.12,trim,.021,false);
 lamp(own,win,1.48,front+.45,9,5);
 if(!openable)hinge.rotation.y=0;
 return {own,hinge,door:own.localToWorld(V(d,0,front+.18))};
}
// The new layout preserves the approved warm/cool style but is independently constructed.
const heroHome=cottage(-4.1,.25,1,wall,true);
cottage(4.1,3.7,-1,lime);cottage(-4.4,7.9,1,lime);cottage(4.3,10.0,-1,wall);
// A gateway with genuine hanging lathed bell and visible clapper.
for(const x of [-1.45,1.45]){
 rounded(scene,x,1.34,5.45,.40,2.68,.43,lime,.045);
 rounded(scene,x,.18,5.45,.51,.36,.54,tile,.03);rounded(scene,x,2.68,5.45,.55,.17,.55,wall,.025);
}
rounded(scene,0,2.81,5.45,3.36,.23,.34,wood,.038);
const bellPivot=group(scene,0,2.66,5.45);
pole(bellPivot,V(0,0,0),V(0,-.13,0),.013,metal);
const profile=[[.061,-.10],[.074,-.12],[.085,-.19],[.116,-.30],[.161,-.36],[.184,-.39],[.181,-.409],[.163,-.408],[.147,-.38],[.103,-.31],[.075,-.20],[.061,-.12]].map(([x,y])=>new THREE.Vector2(x,y));
mesh(new THREE.LatheGeometry(profile,36),brass,bellPivot);
pole(bellPivot,V(0,-.17,0),V(0,-.38,0),.009,metal);
ell(bellPivot,0,-.41,0,.045,.038,.045,metal);
function tree(x,z,h){
 const trunkTop=V(x+.1,h*.68,z+.08);pole(scene,V(x,0,z),trunkTop,.18,wood,.105);
 for(let j=0;j<4;j++){const a=j*Math.PI/2+random()*.4;const end=V(x+Math.cos(a)*.84,h*.76,z+Math.sin(a)*.84);
  pole(scene,trunkTop,end,.065,wood,.028);ell(scene,end.x,end.y,end.z,.94,.68,.98,j%2?leaf:leaf2);
 }
 ell(scene,x,h*.87,z,1.05,.88,1.1,leaf);
}
tree(-4.2,-2.7,4.1);tree(3.7,5.9,4.9);tree(-3.7,13.1,4.9);tree(5.2,13.7,4.2);
for(let i=0;i<18;i++){const x=(i%2?1:-1)*(2.3+random()*1.7),z=-3.8+random()*18;ell(scene,x,.18,z,.25+random()*.3,.21,.4,leaf2,false)}
for(const [x,z] of [[-2.1,.35],[-2.2,1.95],[2.6,3.0],[2.7,4.7],[-2.5,6.7]]){
 const shape=[[.10,0],[.19,.05],[.25,.22],[.18,.45],[.11,.49],[.16,.52],[.16,.56],[.105,.56],[.10,.51]].map(([a,b])=>new THREE.Vector2(a,b));
 mesh(new THREE.LatheGeometry(shape,22),potMat,scene,x,0,z);
 disk(scene,x,.557,z,.105,.105,wood);
}
for(let i=0;i<12;i++)rounded(scene,-2.18,.46,7.0+i*.54,.085,.92,.085,wood,.013);
for(const h of [.30,.68])pole(scene,V(-2.18,h,7),V(-2.18,h,12.95),.037,wood);
// Fully original stylized adult model. Consistent kurta, teal trousers, reddish scarf and brass lantern.
function lanternModel(parent,x,y,z,burning=true){
 const g=group(parent,x,y,z),shell=burning?lightglass.clone():darkGlass;
 const baseGeom=new THREE.CylinderGeometry(.087,.10,.055,18);
 mesh(baseGeom,metal,g,0,-.18,0);mesh(baseGeom,metal,g,0,.045,0);
 mesh(new THREE.CylinderGeometry(.072,.078,.19,16),shell,g,0,-.07,0);
 for(let i=0;i<5;i++){const a=i*2*Math.PI/5;pole(g,V(.083*Math.cos(a),-.18,.083*Math.sin(a)),V(.083*Math.cos(a),.045,.083*Math.sin(a)),.008,brass)}
 const tor=mesh(new THREE.TorusGeometry(.068,.011,8,20,Math.PI),brass,g,0,.066,0);tor.rotation.z=0;
 const light=burning?new THREE.PointLight('#ffbd69',6,4.4,2):null;
 if(light){light.position.set(0,-.065,0);g.add(light)}
 return {g,light,shell};
}
function buildFace(parent){
 const head=group(parent,0,1.60,0);
 ell(head,0,0,0,.143,.18,.125,skin);
 ell(head,0,.102,-.018,.147,.097,.127,hair);ell(head,0,.01,-.079,.139,.12,.072,hair);
 for(const i of [-1,1]){
  ell(head,i*.142,-.012,-.005,.026,.047,.038,skin);
  ell(head,i*.056,.014,.114,.028,.018,.012,white);
  ell(head,i*.056,.015,.125,.011,.012,.005,pupil);
  const brow=ell(head,i*.055,.052,.115,.031,.007,.010,hair);brow.rotation.z=-i*.15;
 }
 ell(head,0,-.014,.124,.025,.043,.03,skin);ell(head,0,-.039,.149,.026,.016,.018,skin);
 for(const i of [-1,1]){const m=ell(head,i*.026,-.060,.135,.028,.010,.008,hair);m.rotation.z=-i*.12}
 ell(head,0,-.085,.122,.034,.008,.007,lips);
 return head;
}
const hari=group(scene,0,0,.94);
const upper=group(hari,0,.93,0);
capsule(upper,0,.26,0,.223,.29,cotton,[1,1,.72]);
rounded(upper,0,.42,.167,.035,.36,.012,seam,.008);
for(const y of [.30,.43,.55])ell(upper,0,y,.178,.010,.010,.004,brass);
capsule(upper,0,.61,0,.065,.075,skin,[1,1,.9]);
capsule(upper,-.17,.49,-.015,.077,.17,scarf,[1,.55,1.18]);
rounded(upper,-.164,.27,-.134,.139,.40,.045,scarf,.027);
const head=buildFace(hari);
const legs=[], arms=[], sandals=[];
for(const side of [-1,1]){
 const hip=group(hari,side*.115,.86,0);
 capsule(hip,0,-.18,0,.091,.26,teal,[1,1,.91]);
 const knee=group(hip,0,-.40,0);capsule(knee,0,-.17,0,.071,.26,teal,[1,1,.94]);
 ell(knee,0,-.384,0,.047,.033,.053,skin);
 const foot=group(knee,0,-.40,0);ell(foot,0,-.008,.054,.066,.041,.126,skin);
 const sandal=rounded(foot,0,-.052,.063,.144,.035,.26,shoe,.019);rounded(foot,0,.017,.065,.137,.025,.061,shoe,.009);
 legs.push({hip,knee,foot});sandals.push(sandal);
 const shoulder=group(upper,side*.237,.45,0);capsule(shoulder,0,-.12,0,.069,.16,cotton,[1,1,1]);
 const elbow=group(shoulder,0,-.245,0);capsule(elbow,0,-.10,0,.046,.137,skin,[1,1,.92]);ell(elbow,0,-.202,.006,.046,.065,.038,skin);
 arms.push({shoulder,elbow});
}
const handLantern=lanternModel(arms[1].elbow,0,-.30,.014,true);
// An original mother figure in silhouette, visible only once the door begins opening.
const mother=group(scene,-3.02,0,heroHome.door.z);
mother.rotation.y=Math.PI/2;
const skirtGeo=new THREE.CylinderGeometry(.14,.27,.87,16);mesh(skirtGeo,sari,mother,0,.45,0);
capsule(mother,0,1.10,0,.19,.29,sari,[.93,1,.72]);ell(mother,0,1.49,0,.13,.17,.115,skin);
ell(mother,0,1.59,-.018,.14,.08,.13,hair);ell(mother,0,1.47,-.096,.08,.105,.07,hair);
rounded(mother,.14,1.03,.09,.085,.52,.075,sariEdge,.025);
const momArm=group(mother,.18,1.17,0);capsule(momArm,0,-.12,0,.047,.17,sari,[1,1,1]);ell(momArm,0,-.26,.04,.045,.074,.037,skin);
const abandonedLantern=lanternModel(scene,0,.20,5.4,false);
// Physical barefoot impressions, attached to the ground, independent of overlays.
function footPrint(x,z,theta=0){
 const g=group(scene,x,.027,z);g.rotation.y=theta;
 const sh=new THREE.Shape();sh.moveTo(-.055,-.155);sh.bezierCurveTo(-.102,-.13,-.086,-.035,-.066,.015);
 sh.bezierCurveTo(-.10,.07,-.14,.15,-.089,.207);sh.bezierCurveTo(-.035,.24,.09,.229,.108,.14);
 sh.bezierCurveTo(.12,.075,.062,.04,.065,-.03);sh.bezierCurveTo(.091,-.12,.062,-.159,-.055,-.155);
 const o=mesh(new THREE.ShapeGeometry(sh,10),footMat,g,0,0,0,false);o.rotation.x=-Math.PI/2;
 for(const [a,b,r] of [[-.076,.276,.041],[-.025,.292,.034],[.026,.281,.029],[.073,.26,.025],[.108,.233,.020]])disk(g,a,.001,-b,r,r*.85,footMat);
 return g;
}
const oldPrints=[footPrint(0,2.96,.12),footPrint(-.14,5.94,0),footPrint(.19,6.48,.12)];
const reachingPrints=[footPrint(-.64,.69,Math.PI/2),footPrint(-1.47,.99,Math.PI/2)];
const shots=[
 {a:0,b:2.28,eye:[1.13,1.73,2.14],target:[0,1.43,.94],fov:42,drift:[-.12,.02,-.08],name:'Hari relief'},
 {a:2.28,b:7.44,eye:[.79,.74,1.24],target:[0,.07,2.96],fov:43,drift:[.11,0,.13],name:'larger old foot impression'},
 {a:7.44,b:10.3,eye:[.74,1.83,-1.69],target:[-.89,1.03,.94],fov:48,drift:[-.25,0,.12],name:'walking toward home'},
 {a:10.3,b:15.98,eye:[-1.55,1.63,2.33],target:[-1.54,1.40,.94],fov:43,drift:[-.06,.02,-.12],name:'looking back'},
 {a:15.98,b:19.26,eye:[-.65,1.19,1.35],target:[-1.73,1.02,.91],fov:39,drift:[-.09,.01,.03],name:'lantern trembling'},
 {a:19.26,b:21.66,eye:[-.31,1.62,1.77],target:[-2.00,1.24,.95],fov:40,drift:[-.06,.02,.03],name:'knocking'},
 {a:21.66,b:29.26,eye:[.25,1.71,1.89],target:[-1.95,1.23,.95],fov:45,drift:[-.14,.03,.08],name:'mother speaks and Hari replies'},
 {a:29.26,b:36.1,eye:[.32,1.82,3.66],target:[0,2.35,5.45],fov:37,drift:[.10,.01,.12],name:'silent bell'},
 {a:36.1,b:41.54,eye:[-.31,.83,2.03],target:[-1.24,.23,.87],fov:42,drift:[-.09,-.015,-.09],name:'prints approaching home'},
 {a:41.54,b:44.48,eye:[.30,1.77,1.97],target:[-2.04,1.06,.94],fov:46,drift:[-.16,.02,-.03],name:'door opens and Hari enters'},
 {a:44.48,b:47.58,eye:[.34,1.16,-.10],target:[-2.03,.48,.94],fov:39,drift:[-.10,.01,.08],name:'morning empty doorstep'},
 {a:47.58,b:60,eye:[.78,.78,3.99],target:[0,.28,5.40],fov:37,drift:[-.15,.01,.19],name:'abandoned lantern reveal'},
];
function pose(t){
 let x=0,z=.94,angle=0,walk=0,phase=0;
 if(t<7.44){angle=-Math.PI/2*sm((t-4.9)/2.5)}
 else if(t<10.3){const k=sm((t-7.44)/2.86);x=-1.60*k;angle=-Math.PI/2;walk=Math.sin(k*Math.PI)*.68;phase=k*Math.PI*4.5}
 else if(t<41.54){x=-1.60;angle=-Math.PI/2}
 else if(t<44.48){const k=sm((t-42.35)/2.02);x=-1.60-2.17*k;angle=-Math.PI/2;walk=Math.sin(k*Math.PI)*.75;phase=k*4.9*Math.PI}
 else{x=-3.9;angle=-Math.PI/2}
 hari.position.set(x,0,z);hari.rotation.y=angle;hari.visible=t<44.48;
 upper.position.y=.93+.013*Math.cos(phase*2)*walk+.004*Math.sin(t*1.8);
 upper.rotation.z=.014*Math.sin(phase)*walk;
 for(let i=0;i<2;i++){const a=phase+i*Math.PI,{hip,knee,foot}=legs[i];
  hip.rotation.x=.34*Math.sin(a)*walk;knee.rotation.x=-.42*Math.max(0,Math.cos(a))*walk;foot.rotation.x=.08*Math.sin(a)*walk;
 }
 const knock=sm((t-19.26)/.36)*(1-sm((t-21.15)/.51)),raise=sm((t-15.1)/1.1)*(1-sm((t-19.0)/.35));
 arms[0].shoulder.rotation.x=-.88*knock+.18*Math.sin(phase)*walk;arms[0].elbow.rotation.x=-.73*knock-.12*Math.sin(t*15)*knock;
 arms[1].shoulder.rotation.x=-.44-.26*raise;arms[1].elbow.rotation.x=-.55-.06*Math.sin(t*1.9);
 head.rotation.y=.90*sm((t-10.3)/1.6)*(1-sm((t-15.0)/.98))+.10*Math.sin(t*1.1);
 head.rotation.x=.12*(1-sm(t/3.5))+.19*sm((t-36.1)/1.3)*(1-sm((t-41)/.54));
 // Approximate ground contact, preserve world transforms without artificial camera motion.
 hari.updateMatrixWorld(true);let low=99;
 for(const sandal of sandals)low=Math.min(low,sandal.getWorldPosition(V(0,0,0)).y-.018);
 hari.position.y+=.008-low;
 handLantern.light.intensity=(t>=15.98&&t<19.26?4.7+1.7*Math.sin(t*13)*Math.sin(t*7):6);
 handLantern.shell.emissiveIntensity=t>=15.98&&t<19.26?.52+.20*Math.sin(t*13):.75;
 // Door actually swings inward; the warm interior and mother are visible through the aperture.
 heroHome.hinge.rotation.y=1.48*sm((t-41.54)/.75)*(1-sm((t-44.2)/.28));
 mother.visible=t>=41.70&&t<44.48;momArm.rotation.x=-.64*sm((t-41.7)/.7);
 bellPivot.rotation.x=t>=29.26&&t<36.1?.27*Math.sin((t-29.26)*4.1)*Math.exp(-(t-29.26)*.31):0;
 oldPrints.forEach(o=>o.visible=t<44.48);reachingPrints.forEach((o,i)=>o.visible=t>=[38.4,40.0][i]&&t<44.48);
 abandonedLantern.g.visible=t>=44.48;
 const dawn=t>=44.48?1:0;scene.background.copy(n).lerp(dawnColor,dawn);scene.fog.color.copy(scene.background);
 hemi.color.set(dawn?'#e7d2b2':'#a0c0ff');hemi.intensity=dawn?1.75:1.06;moon.color.set(dawn?'#ffdea8':'#91b6ff');moon.intensity=dawn?2.05:2.25;
 warmLights.forEach(([l,val])=>l.intensity=dawn?0:val);handLantern.light.visible=!dawn;
 const s=shots.find(x=>x.a<=t&&t<x.b);if(!s)throw new Error('time outside shot map');
 const q=sm((t-s.a)/(s.b-s.a));camera.position.set(...s.eye).addScaledVector(V(...s.drift),q);
 camera.fov=s.fov;camera.updateProjectionMatrix();camera.lookAt(V(...s.target));
 return s.name;
}
function frame(i){
 if(!Number.isInteger(i)||i<0||i>=duration*fps)throw new Error('frame index out of range');
 const name=pose(i/fps);renderer.render(scene,camera);const err=renderer.getContext().getError();
 if(err!==0)throw new Error('WebGL error '+err);
 return {name,frame:i,url:renderer.domElement.toDataURL('image/jpeg',.96)};
}
const gl=renderer.getContext(),debug=gl.getExtension('WEBGL_debug_renderer_info');
window.renderVillageFrame=frame;
window.villageReceipt={width,height,fps,duration,shadows:true,webglVersion:gl.getParameter(gl.VERSION),
 renderer:debug?gl.getParameter(debug.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),threeRevision:THREE.REVISION,
 sceneShots:shots.map(({a,b,name})=>({a,b,name})),assetPolicy:'original procedural geometry only; no private baseline code or audio'};
