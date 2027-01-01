import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const W=1280,H=720;
const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false});
renderer.setSize(W,H); renderer.setPixelRatio(1); renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.toneMapping=THREE.ACESFilmicToneMapping; renderer.toneMappingExposure=1.2;
renderer.shadowMap.enabled=true; renderer.shadowMap.type=THREE.PCFSoftShadowMap;
document.body.style.margin='0'; document.body.style.overflow='hidden'; document.body.appendChild(renderer.domElement);

const scene=new THREE.Scene();
scene.background=new THREE.Color('#9bc7d0');
scene.fog=new THREE.Fog('#9bc7d0',24,58);
const camera=new THREE.PerspectiveCamera(42,W/H,0.1,120);
scene.add(new THREE.HemisphereLight(0xd9f3ff,0x40502c,2.0));
const sun=new THREE.DirectionalLight(0xffe0a8,3.2); sun.position.set(-9,15,8); sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048); sun.shadow.camera.left=-22; sun.shadow.camera.right=22; sun.shadow.camera.top=22; sun.shadow.camera.bottom=-22; scene.add(sun);
const fill=new THREE.DirectionalLight(0x8ab9d1,1.2); fill.position.set(8,7,-10); scene.add(fill);

const mat=(color,roughness=1,metalness=0)=>new THREE.MeshStandardMaterial({color,roughness,metalness});
const groundMat=mat('#496b3c'), waterMat=new THREE.MeshStandardMaterial({color:'#3b9fb0',roughness:0.22,metalness:0.12,transparent:true,opacity:0.94});
const trunkMat=mat('#59402b'), leafMats=['#214d37','#2d6441','#39774a'].map(c=>mat(c));
const rockMats=['#68746b','#7c8578','#59665f'].map(c=>mat(c));

const ground=new THREE.Mesh(new THREE.PlaneGeometry(100,100),groundMat); ground.rotation.x=-Math.PI/2; ground.position.y=-0.12; ground.receiveShadow=true; scene.add(ground);
// Low rolling banks, built as broad rounded mounds.
for(let i=0;i<18;i++){
 const x=(i%2?1:-1)*(4.3+(i%4)*1.1), z=-13+i*1.65;
 const mound=new THREE.Mesh(new THREE.SphereGeometry(1,18,12),mat(i%3===0?'#557747':'#62834a'));
 mound.scale.set(3.2+(i%3),0.65+(i%4)*0.12,2.4); mound.position.set(x,-0.28,z); mound.receiveShadow=true; scene.add(mound);
}
// Winding river ribbon with a little surface variation.
const riverGeo=new THREE.BufferGeometry(), verts=[], inds=[];
const N=90;
for(let i=0;i<=N;i++){const z=15-i*30/N, center=1.0*Math.sin(z*0.23); for(let j=0;j<2;j++){const x=center+(j?1.55:-1.55); verts.push(x,-0.015+0.018*Math.sin(z*1.7+j),z);}}
for(let i=0;i<N;i++){let a=i*2; inds.push(a,a+1,a+2,a+1,a+3,a+2);}
riverGeo.setAttribute('position',new THREE.Float32BufferAttribute(verts,3)); riverGeo.setIndex(inds); riverGeo.computeVertexNormals();
const river=new THREE.Mesh(riverGeo,waterMat); river.receiveShadow=true; scene.add(river);

// Layered mountain silhouettes.
for(let i=0;i<9;i++){
 const h=8+(i%4)*2.1, r=6+(i%3)*1.5;
 const m=new THREE.Mesh(new THREE.ConeGeometry(r,h,7),mat(i%2?'#607f82':'#718e8d'));
 m.position.set(-22+i*5.6,h/2-0.4,-27-(i%2)*2); m.rotation.y=0.35*(i%3); scene.add(m);
 const snow=new THREE.Mesh(new THREE.ConeGeometry(r*0.34,h*0.30,7),mat('#dce7dc'));
 snow.position.set(m.position.x,h*0.82-0.3,m.position.z); snow.rotation.y=m.rotation.y; scene.add(snow);
}
// Fir trees on both banks.
function tree(x,z,s=1,variant=0){
 const g=new THREE.Group(); g.position.set(x,0,z); g.scale.setScalar(s);
 const trunk=new THREE.Mesh(new THREE.CylinderGeometry(0.12,0.2,1.35,7),trunkMat); trunk.position.y=0.65; trunk.castShadow=true; g.add(trunk);
 for(let k=0;k<3;k++){const h=1.7-k*0.28, rad=1.05-k*0.19; const crown=new THREE.Mesh(new THREE.ConeGeometry(rad,h,8),leafMats[(variant+k)%3]); crown.position.y=1.25+k*0.72; crown.castShadow=true; crown.receiveShadow=true; g.add(crown);}
 scene.add(g);
}
for(let i=0;i<48;i++){
 const side=i%2===0?-1:1, z=-16+(i*7%32), x=side*(3.5+(i*13%45)/10);
 tree(x,z,0.72+(i*17%8)/10,i%3);
}
// Scatter boulders along the riverbanks.
for(let i=0;i<34;i++){
 const side=i%2===0?-1:1,z=-14+(i*19%29),x=side*(2.0+(i*11%20)/10);
 const b=new THREE.Mesh(new THREE.DodecahedronGeometry(0.35+(i%4)*0.16,0),rockMats[i%3]);
 b.position.set(x,0.15,z); b.scale.y=0.65+(i%3)*0.2; b.rotation.set(i*.7,i*.31,i*.2); b.castShadow=true; scene.add(b);
}
// Flower and grass tufts as small colourful points of detail.
for(let i=0;i<110;i++){
 const a=i*2.399, r=3.0+(i%9)*0.48, x=Math.cos(a)*r, z=Math.sin(a)*r*1.5;
 if(Math.abs(x-1.0*Math.sin(z*.23))<1.9) continue;
 const flower=new THREE.Mesh(new THREE.SphereGeometry(0.055+(i%3)*0.018,7,6),mat(['#f4d47a','#e9a8a0','#d8e4b4'][i%3]));
 flower.position.set(x,0.18,z); scene.add(flower);
}
// Small stepping stones in the shallows.
for(let i=0;i<9;i++){
 const s=new THREE.Mesh(new THREE.CylinderGeometry(0.28,0.34,0.14,9),mat('#9b9c83'));
 s.position.set(1.0*Math.sin((i-4)*0.7),0.06,(i-4)*0.53); s.castShadow=true; scene.add(s);
}

let bridge=null;
const loader=new GLTFLoader();
loader.load('/jungle-cradle.glb',g=>{
 bridge=g.scene; bridge.position.set(0,0.12,0); bridge.castShadow=true; bridge.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}}); scene.add(bridge);
 // Rail posts and rails dress the Sculta-generated deck as a footbridge.
 const postMat=mat('#50301d'), railMat=mat('#744522');
 for(const x of [-1.85,1.85]) for(const z of [-0.48,0.48]){
  const p=new THREE.Mesh(new THREE.BoxGeometry(0.13,0.85,0.13),postMat);p.position.set(x,0.62,z);p.castShadow=true;scene.add(p);
 }
 for(const z of [-0.48,0.48]){const rail=new THREE.Mesh(new THREE.BoxGeometry(3.9,0.14,0.14),railMat);rail.position.set(0,0.99,z);rail.castShadow=true;scene.add(rail);}
 window.MODEL_READY=true;
},undefined,e=>{document.body.dataset.error=String(e);});
window.MODEL_READY=false;
window.renderFrame=(t)=>{
 const p=Math.max(0,Math.min(1,t/10));
 const angle=-0.28+p*Math.PI*0.92;
 camera.position.set(12*Math.sin(angle),6.2+0.45*Math.sin(p*Math.PI*2),12*Math.cos(angle));
 camera.lookAt(0,1.3,-1.2);
 if(bridge) bridge.rotation.y=0.008*Math.sin(p*Math.PI*2);
 waterMat.color.setHSL(0.52+0.012*Math.sin(t*1.2),0.48,0.43+0.025*Math.sin(t*2));
 renderer.render(scene,camera);
};
