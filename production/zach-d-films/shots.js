import * as THREE from 'three';
import { makeHuman } from './human.js';
import { cam, place, range, smooth, easeInOut } from './anim.js';

export const DURATION = 6.0;
export const CAPTIONS = [
  [0.15, 'MILO AND THE MOON SEED'],
  [2.05, 'A LITTLE MAGIC GROWS'],
  [4.05, 'A GARDEN OF LIGHT', 5.8],
];
export const FADES = [];

function buildMiloScene({ makeStage }) {
  const scene = makeStage({ shadowSize: 3.2, sunDir: [-3, 6, 4], sun: 2.0 });
  const milo = makeHuman('archer');
  milo.root.position.set(-0.18, 0, 0);
  milo.root.rotation.y = -0.12;
  milo.root.scale.setScalar(1.08);
  scene.add(milo.root);

  const pot = new THREE.Group();
  pot.position.set(0.68, 0, 0.12);
  const clay = new THREE.MeshStandardMaterial({ color: 0xb95f43, roughness: 0.62 });
  const soil = new THREE.MeshStandardMaterial({ color: 0x38271d, roughness: 0.95 });
  const green = new THREE.MeshStandardMaterial({ color: 0x2c9b61, roughness: 0.48 });
  const petalMat = new THREE.MeshStandardMaterial({ color: 0x9b69e8, roughness: 0.32, emissive: 0x32105c, emissiveIntensity: 0.18 });
  const gold = new THREE.MeshStandardMaterial({ color: 0xffd64a, emissive: 0xffa900, emissiveIntensity: 0.75, roughness: 0.22 });
  const potBody = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.29, 0.42, 40), clay);
  potBody.position.y = 0.22; potBody.castShadow = potBody.receiveShadow = true; pot.add(potBody);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.235, 0.035, 10, 40), clay);
  rim.rotation.x = Math.PI / 2; rim.position.y = 0.43; pot.add(rim);
  const dirt = new THREE.Mesh(new THREE.CylinderGeometry(0.215, 0.215, 0.025, 36), soil);
  dirt.position.y = 0.43; pot.add(dirt);
  scene.add(pot);

  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.04, 1, 16), green);
  stem.position.set(0.68, 0.55, 0.12); stem.scale.y = 0.01; stem.castShadow = true; scene.add(stem);
  const leaves = [];
  for (const side of [-1, 1]) {
    const leaf = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 12), green);
    leaf.scale.set(1.5, 0.38, 0.55); leaf.position.set(0.68 + side * 0.11, 0.72, 0.12); leaf.rotation.z = side * -0.45; scene.add(leaf); leaves.push(leaf);
  }
  const bloom = new THREE.Group();
  for (let i = 0; i < 7; i++) {
    const petal = new THREE.Mesh(new THREE.SphereGeometry(0.12, 18, 14), petalMat);
    petal.scale.set(0.72, 1.35, 0.48);
    const a = i * Math.PI * 2 / 7;
    petal.position.set(Math.cos(a) * 0.11, Math.sin(a) * 0.11, 0);
    petal.rotation.z = -a;
    bloom.add(petal);
  }
  const centre = new THREE.Mesh(new THREE.SphereGeometry(0.105, 20, 16), gold);
  bloom.add(centre); bloom.position.set(0.68, 1.58, 0.12); bloom.scale.setScalar(0.001); scene.add(bloom);
  const glow = new THREE.PointLight(0xffd36a, 0, 2.5); glow.position.set(0.68, 1.55, 0.35); scene.add(glow);

  const seed = new THREE.Mesh(new THREE.IcosahedronGeometry(0.10, 1), gold);
  seed.position.set(0.68, 0.62, 0.12); scene.add(seed);
  const sparkles = [];
  for (let i = 0; i < 12; i++) {
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.018 + (i % 3) * 0.006, 12, 8), new THREE.MeshBasicMaterial({ color: 0xfff1a6 }));
    scene.add(m); sparkles.push(m);
  }

  const camera = cam(34);
  return {
    scene, camera,
    update(t) {
      const reveal = smooth(range(t, 0.6, 1.35));
      const growth = smooth(range(t, 1.0, 4.25));
      const wave = smooth(range(t, 3.8, 4.7));
      stem.scale.y = Math.max(0.01, growth);
      stem.position.y = 0.55 + 0.48 * growth;
      bloom.position.y = 0.72 + 0.86 * growth;
      bloom.scale.setScalar(0.001 + growth * 0.92);
      bloom.rotation.y = t * 0.35;
      leaves.forEach((leaf, i) => { leaf.position.y = 0.68 + growth * 0.25; leaf.scale.set(1.5 * growth, 0.38 * growth, 0.55 * growth); });
      seed.visible = growth < 0.35;
      seed.position.y = 0.62 + 0.18 * reveal;
      glow.intensity = growth * 2.2;
      petalMat.emissiveIntensity = 0.12 + growth * 0.42;
      milo.setPose({
        spine: [0.015 * Math.sin(t * 2), 0, 0], chest: [0.025 * Math.sin(t * 2.4), 0, 0],
        neck: [-0.06 * reveal, 0.16 * reveal, 0], head: [0.04 * Math.sin(t * 2.3), -0.12 * reveal, 0],
        lSh: [-0.18 - wave * 0.95, 0, 0.18], lEl: [-0.25 - wave * 0.55, 0, 0],
        rSh: [-0.12 - wave * 0.5, 0, -0.15], rEl: [-0.18, 0, 0],
        lHip: [0.025 * Math.sin(t * 2), 0, 0.06], rHip: [-0.025 * Math.sin(t * 2), 0, -0.06],
      });
      milo.setMouth(0.15 + wave * 0.7);
      milo.root.rotation.y = -0.12 + reveal * 0.12 + Math.sin(t * 1.4) * 0.025;
      sparkles.forEach((m, i) => {
        const a = t * 1.2 + i * Math.PI * 2 / sparkles.length;
        const r = 0.28 + (i % 3) * 0.07;
        m.position.set(0.68 + Math.cos(a) * r, 0.95 + growth * 0.65 + Math.sin(a * 1.3) * 0.22, 0.36 + Math.sin(a) * 0.12);
        m.scale.setScalar(growth * (0.25 + 0.75 * (0.5 + 0.5 * Math.sin(t * 5 + i))));
      });
      const k = easeInOut(range(t, 0, 5.8));
      place(camera, [-0.02 + 0.08 * k, 1.52 + 0.025 * Math.sin(t * 0.8), 4.55 - 0.28 * k], [0.18, 1.03 + 0.08 * reveal, 0.08]);
      return { dof: { focus: 4.0, aperture: 0.0018, maxblur: 0.006 }, bloom: 0.52, exposure: 1.03 };
    },
  };
}
export const SHOTS = [{ start: 0, end: DURATION, build: buildMiloScene }];
