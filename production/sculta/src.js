import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const W=1280,H=720;
const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false});
renderer.setSize(W,H); renderer.setPixelRatio(1); renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.toneMapping=THREE.ACESFilmicToneMapping; renderer.toneMappingExposure=1.18;
renderer.shadowMap.enabled=true; renderer.shadowMap.type=THREE.PCFSoftShadowMap;
document.body.style.margin='0';document.body.style.overflow='hidden';document.body.style.background='#101a22';document.body.appendChild(renderer.domElement);
const overlay=document.createElement('div');
overlay.style.cssText='position:fixed;inset:0;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;padding:0 90px 58px;box-sizing:border-box;color:#fff;text-align:center;font-family:Georgia,serif;text-shadow:0 2px 12px #071018;pointer-events:none;background:linear-gradient(0deg,rgba(5,13,18,.48),transparent 34%)';
overlay.innerHTML='<div id="chapter" style="font-size:34px;letter-spacing:2px;font-weight:bold"></div><div id="caption" style="font:20px Arial,sans-serif;margin-top:12px;max-width:850px;line-height:1.4"></div>';
document.body.appendChild(overlay);
const chapter=document.getElementById('chapter'),caption=document.getElementById('caption');
const scene=new THREE.Scene();scene.background=new THREE.Color('#9bc7d0');scene.fog=new THREE.Fog('#9bc7d0',30,78);
const camera=new THREE.PerspectiveCamera(39,W/H,.1,160);
scene.add(new THREE.HemisphereLight(0xdff5ff,0x39472b,2.1));
const sun=new THREE.DirectionalLight(0xffd9a0,3.1);sun.position.set(-12,18,9);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);scene.add(sun);
const fill=new THREE.DirectionalLight(0x8ab9d1,1.4);fill.position.set(10,8,-12);scene.add(fill);
const mat=(c,r=0.9,m=0)=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m});
const mats={ground:mat('#47683c'),water:mat('#369eae',.22,.12),bark:mat('#563923'),leaf:[mat('#1e4b35'),mat('#2d6844'),mat('#3b7950')],rock:mat('#778278'),gold:mat('#ffd45d',.35),cream:mat('#f3e4c5')};
function add(mesh,parent=scene){mesh.castShadow=true;mesh.receiveShadow=true;parent.add(mesh);return mesh;}
const ground=add(new THREE.Mesh(new THREE.PlaneGeometry(120,120),mats.ground));ground.rotation.x=-Math.PI/2;ground.position.y=-.18;ground.receiveShadow=true;
for(let i=0;i<18;i++){let x=(i%2?1:-1)*(5+(i%4)),z=-24+i*2.7;let m=add(new THREE.Mesh(new THREE.SphereGeometry(1,16,12),mat(i%2?'#5b7948':'#66854d')));m.scale.set(4,.72,3);m.position.set(x,-.32,z);}
const riverPts=[];for(let i=0;i<=36;i++){let z=18-i;riverPts.push(new THREE.Vector3(Math.sin(z*.19)*1.4,-.04,z));}
const curve=new THREE.CatmullRomCurve3(riverPts);const water=add(new THREE.Mesh(new THREE.TubeGeometry(curve,180,1.45,10,false),mats.water));water.scale.y=.035;
for(let i=0;i<11;i++){let h=10+(i%4)*2,r=7+(i%3);let m=add(new THREE.Mesh(new THREE.ConeGeometry(r,h,7),mat(i%2?'#627e80':'#789293')));m.position.set(-30+i*6,h/2-1,-37);let cap=add(new THREE.Mesh(new THREE.ConeGeometry(r*.34,h*.28,7),mat('#e0e9df')));cap.position.set(m.position.x,h*.82-1,m.position.z);}
function tree(x,z,s=1,v=0){let g=new THREE.Group();g.position.set(x,0,z);g.scale.setScalar(s);let tr=add(new THREE.Mesh(new THREE.CylinderGeometry(.13,.22,1.5,7),mats.bark),g);tr.position.y=.7;for(let k=0;k<3;k++){let c=add(new THREE.Mesh(new THREE.ConeGeometry(1.12-k*.2,1.8,8),mats.leaf[(v+k)%3]),g);c.position.y=1.35+k*.72;}scene.add(g);}
for(let i=0;i<66;i++){let side=i%2?1:-1;tree(side*(4.5+(i*13%52)/10),-24+(i*17%48),.7+(i*7%7)/10,i%3);}
for(let i=0;i<55;i++){let a=i*2.399,r=2.5+(i%10)*.53;let rock=add(new THREE.Mesh(new THREE.DodecahedronGeometry(.28+(i%4)*.13,0),mats.rock));rock.position.set(Math.cos(a)*r,.12,Math.sin(a)*r*1.5);rock.scale.y=.7;}
for(let i=0;i<9;i++){let st=add(new THREE.Mesh(new THREE.CylinderGeometry(.28,.36,.15,9),mat('#aaa88d')));st.position.set(Math.sin((i-4)*.7),.04,(i-4)*.55);}
let bridge=null;new GLTFLoader().load('/jungle-cradle.glb',g=>{bridge=g.scene;bridge.position.set(0,.12,0);bridge.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});scene.add(bridge);let pm=mat('#50301d'),rm=mat('#744522');for(let x of [-1.85,1.85])for(let z of [-.48,.48]){let p=add(new THREE.Mesh(new THREE.BoxGeometry(.13,.85,.13),pm));p.position.set(x,.62,z);}for(let z of [-.48,.48]){let q=add(new THREE.Mesh(new THREE.BoxGeometry(3.9,.14,.14),rm));q.position.set(0,.99,z);}window.MODEL_READY=true;},undefined,e=>{document.body.dataset.error=String(e);});
window.MODEL_READY=false;

// Handmade, fully procedural cast: silhouettes, faces, ears, paws and expressive eyes.
function sphere(parent,color,pos,scale){let o=add(new THREE.Mesh(new THREE.SphereGeometry(1,18,14),mat(color)),parent);o.position.set(...pos);o.scale.set(...scale);return o;}
function makeCharacter(kind,colors){
 const g=new THREE.Group(), body=new THREE.Group();g.add(body);
 sphere(body,colors.body,[0,.92,0],[.48,.62,.34]);
 sphere(body,colors.belly,[0,.88,.285],[.31,.42,.10]);
 sphere(body,colors.head,[0,1.72,.02],[.48,.46,.4]);
 // muzzle and cheeks
 sphere(body,colors.muzzle,[0,1.57,.37],[.25,.17,.15]);
 sphere(body,'#17191b', [0,1.64,.51],[.065,.05,.045]);
 for(let x of [-.18,.18]){sphere(body,'#fff7e8',[x,1.81,.355],[.105,.12,.055]);sphere(body,'#20252a',[x+.015,1.81,.405],[.045,.065,.025]);}
 if(kind==='fox'){for(let x of [-.29,.29]){let e=add(new THREE.Mesh(new THREE.ConeGeometry(.17,.55,7),mat(colors.head)),body);e.position.set(x,2.15,0);e.rotation.z=x<0?.22:-.22;}sphere(body,'#f2e3d0',[0,.38,-.02],[.12,.2,.12]);}
 if(kind==='rabbit'){for(let x of [-.22,.22]){let e=sphere(body,colors.head,[x,2.28,0],[.13,.48,.12]);e.rotation.z=x<0?-.17:.17;}}
 if(kind==='bear'){for(let x of [-.37,.37])sphere(body,colors.head,[x,2.03,0],[.17,.17,.14]);}
 // arms, legs and feet
 const limbs=[];
 for(let x of [-.35,.35]){let arm=sphere(body,colors.body,[x,1.02,.03],[.15,.39,.16]);arm.rotation.z=x<0?-.35:.35;let leg=sphere(body,colors.body,[x*.68,.35,.03],[.18,.32,.2]);sphere(body,colors.muzzle,[x*.68,.13,.16],[.2,.1,.28]);limbs.push(arm,leg);}
 g.add(body);g.userData={body,limbs,kind};return g;
}
const fox=makeCharacter('fox',{body:'#c76532',head:'#df7a3e',belly:'#f4dfbd',muzzle:'#f4dfbd'});
const rabbit=makeCharacter('rabbit',{body:'#d9d4c9',head:'#eee9dd',belly:'#fff6e9',muzzle:'#fff6e9'});
const bear=makeCharacter('bear',{body:'#85563c',head:'#a66e4a',belly:'#d9b78e',muzzle:'#e8cda9'});
const firefly=new THREE.Group();sphere(firefly,'#e8c84f',[0,0,0],[.16,.16,.2]);for(let x of [-.19,.19]){let w=sphere(firefly,'#d9f3ef',[x,.13,0],[.2,.055,.12]);w.rotation.z=x<0?-.35:.35;}let glow=new THREE.PointLight(0xffd64e,2.8,7);firefly.add(glow);
const cast=[fox,rabbit,bear,firefly];scene.add(fox,rabbit,bear,firefly);
fox.position.set(-1.5,0,2.7);rabbit.position.set(1.6,0,3.4);bear.position.set(0,0,5.3);firefly.position.set(0,2.8,1.4);
const reunionLights=new THREE.Group();scene.add(reunionLights);for(let i=0;i<18;i++){let a=i*2.399;let p=add(new THREE.Mesh(new THREE.SphereGeometry(.075,8,6),mat('#ffeaa0')),reunionLights);p.position.set(Math.cos(a)*(2+i%3),1.2+(i%4)*.3,-5+Math.sin(a)*2);}\nconst rainGroup=new THREE.Group();scene.add(rainGroup);for(let i=0;i<120;i++){let drop=add(new THREE.Mesh(new THREE.CylinderGeometry(.012,.012,.28,4),mat('#a9d4e1')) ,rainGroup);drop.position.set((Math.random()-.5)*30,Math.random()*12,(Math.random()-.5)*30);}
const keys=[
 {t:0,cam:[0,13,24],look:[0,1,-4],fov:54,title:'THE LITTLE LIGHT OF THE FOREST',line:'A small light. A long way home.'},
 {t:10,cam:[-7,4,12],look:[-1,1,3],fov:42,title:'',line:'At the edge of the Whispering Woods, a tiny light trembled in the dusk.'},
 {t:23,cam:[-3,2.8,7],look:[-1.2,1.3,3],fov:32,title:'MIRA THE FOX',line:'“You look lost. I know these woods. I can help.”'},
 {t:36,cam:[4,3.1,8],look:[1.3,1.4,3.3],fov:34,title:'PIP THE RABBIT',line:'“The river is rising. We must hurry before the rain.”'},
 {t:49,cam:[0,3.2,10],look:[0,1.5,5],fov:38,title:'BROM THE BEAR CUB',line:'“I may be small, but I can move the fallen branches!”'},
 {t:62,cam:[0,5,7],look:[0,2.2,1.5],fov:34,title:'LUMI THE FIREFLY',line:'“My family is across the river. I cannot find the way.”'},
 {t:76,cam:[-8,4,11],look:[0,1.2,0],fov:43,title:'THE PLAN',line:'Mira found the trail. Pip spotted the stepping stones. Brom cleared the bridge.'},
 {t:92,cam:[3,3.5,5],look:[0,1.2,0],fov:36,title:'ONE LAST CROSSING',line:'The wind roared. The friends stayed close, following Lumi’s golden glow.'},
 {t:106,cam:[0,2.8,6],look:[0,1.4,2],fov:30,title:'HOME AT LAST',line:'Across the water, hundreds of tiny lights answered Lumi’s call.'},
 {t:114,cam:[0,12,24],look:[0,1,-4],fov:54,title:'',line:'The forest was brighter that night—not from one light, but from four friends.'},
 {t:120,cam:[0,12,24],look:[0,1,-4],fov:54,title:'THE END',line:'A little kindness can light the way.'}
];
function smooth(a){return a*a*(3-2*a);}
function cameraAt(t){let i=0;while(i<keys.length-2&&t>keys[i+1].t)i++;let a=keys[i],b=keys[i+1],p=smooth(Math.max(0,Math.min(1,(t-a.t)/(b.t-a.t))));let lerp=(x,y)=>x+(y-x)*p;camera.position.set(...a.cam.map((v,j)=>lerp(v,b.cam[j])));camera.lookAt(...a.look.map((v,j)=>lerp(v,b.look[j])));camera.fov=lerp(a.fov,b.fov);camera.updateProjectionMatrix();let k=t-a.t;chapter.textContent=(p<.14&&a.title)?a.title:'';caption.textContent=a.line||'';}
function placeCharacter(c,x,z,t,phase=0){c.position.x=x+.14*Math.sin(t*1.2+phase);c.position.z=z+.08*Math.cos(t*.9+phase);c.position.y=.035*Math.sin(t*3+phase);c.rotation.y=.12*Math.sin(t*.8+phase);c.userData.body.rotation.z=.035*Math.sin(t*2+phase);}
window.renderFrame=(t)=>{
 const time=Math.max(0,Math.min(120,t));cameraAt(time);
 placeCharacter(fox,-1.5,2.7,time,0);placeCharacter(rabbit,1.6,3.4,time,1);placeCharacter(bear,0,5.3,time,2);
 if(time<23){fox.visible=time>10;rabbit.visible=false;bear.visible=false;}else{fox.visible=true;rabbit.visible=time>30;bear.visible=time>44;}
 firefly.visible=time>8;firefly.position.set(.7*Math.sin(time*.55),2.1+.55*Math.sin(time*1.4),1.5+.9*Math.cos(time*.55));firefly.rotation.y=time*.8;
 // Friendly group gradually gathers around the bridge and faces the glowing guide.
 if(time>70){fox.position.x=-1.2;rabbit.position.x=1.1;bear.position.set(0,0,4.6);}
 if(time>90){fox.position.set(-1.35,0,1.2);rabbit.position.set(0,0,2.2);bear.position.set(1.35,0,1.5);}
 reunionLights.visible=time>105;
 rainGroup.visible=time>83&&time<106;water.material.color.setHSL(.52+.015*Math.sin(time),.48,.42+.025*Math.sin(time*2));
 sun.intensity=time>83&&time<106?1.7:3.1;scene.background.set(time>83&&time<106?'#657b88':'#9bc7d0');
 renderer.render(scene,camera);
};
