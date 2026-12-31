import * as THREE from 'three';
import { cam, place, range, smooth, easeInOut } from './anim.js';

export const DURATION = 10.0;
export const CAPTIONS = [];
export const FADES = [];

function buildFireflyScene({ makeStage }) {
  const scene = makeStage({ shadowSize: 5.5, sunDir: [-3, 6, 4], sun: 0.18 });
  scene.background = new THREE.Color(0x07131a);
  const groundMat = new THREE.MeshStandardMaterial({ color: 0x102c28, roughness: 0.94 });
  const leafMat = new THREE.MeshStandardMaterial({ color: 0x174b37, roughness: 0.84 });
  const wetLeaf = new THREE.MeshStandardMaterial({ color: 0x2e7457, roughness: 0.22, metalness: 0.05 });
  const glassMat = new THREE.MeshPhysicalMaterial({ color: 0x9ccbd0, roughness: 0.08, transmission: 0.72, transparent: true, opacity: 0.32, metalness: 0.08, side: THREE.DoubleSide });
  const gold = new THREE.MeshStandardMaterial({ color: 0xffd96a, emissive: 0xffb52e, emissiveIntensity: 2.6, roughness: 0.22 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x172329, roughness: 0.7 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(18, 16), groundMat);
  floor.rotation.x = -Math.PI / 2; floor.position.y = -0.06; scene.add(floor);

  // Greenhouse ribs and broken panes establish a readable, miniature environment.
  for (let i = 0; i < 5; i++) {
    const x = -3.8 + i * 1.9;
    const rib = new THREE.Mesh(new THREE.TorusGeometry(3.4, 0.045, 8, 48, Math.PI), dark);
    rib.rotation.z = Math.PI; rib.position.set(x, 2.5, -2.8); scene.add(rib);
  }
  for (let i = 0; i < 8; i++) {
    const x = -4.5 + i * 1.25;
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.045, 2.8, 7), leafMat);
    stem.position.set(x, 1.25, -1.8 + (i % 3) * 0.55); stem.rotation.z = (i % 2 ? -1 : 1) * 0.22; scene.add(stem);
    for (let j = 0; j < 5; j++) {
      const leaf = new THREE.Mesh(new THREE.SphereGeometry(0.32, 12, 9), j % 2 ? wetLeaf : leafMat);
      leaf.scale.set(1.4, 0.35, 0.7); leaf.position.set(x + Math.sin(j * 1.7) * 0.42, 0.65 + j * 0.48, -1.75 + (i % 3) * 0.55); leaf.rotation.z = j % 2 ? -0.55 : 0.55; scene.add(leaf);
    }
  }
  const shards = [];
  for (let i = 0; i < 9; i++) {
    const shard = new THREE.Mesh(new THREE.PlaneGeometry(0.35 + (i % 3) * 0.2, 0.55 + (i % 2) * 0.25), glassMat);
    shard.position.set(-2.9 + i * 0.72, 0.06 + (i % 3) * 0.025, 1.1 + (i % 2) * 0.4);
    shard.rotation.set(0.2 * i, 0.15 * i, 0.3 * i); scene.add(shard); shards.push(shard);
  }
  const firefly = new THREE.Group();
  const abdomen = new THREE.Mesh(new THREE.SphereGeometry(0.16, 24, 16), gold); abdomen.scale.set(0.9, 1.2, 1.15); firefly.add(abdomen);
  const thorax = new THREE.Mesh(new THREE.SphereGeometry(0.105, 20, 14), dark); thorax.position.y = 0.17; firefly.add(thorax);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.09, 20, 14), dark); head.position.set(0, 0.28, 0.02); firefly.add(head);
  const eyeMat = new THREE.MeshBasicMaterial({ color: 0xeaf6e8 });
  for (const side of [-1, 1]) {
    const eye = new THREE.Mesh(new THREE.SphereGeometry(0.022, 10, 8), eyeMat); eye.position.set(side * 0.055, 0.3, 0.09); firefly.add(eye);
    const wing = new THREE.Mesh(new THREE.SphereGeometry(0.12, 16, 10), glassMat);
    wing.scale.set(1.8, 0.24, 0.72); wing.position.set(side * 0.13, 0.22, -0.05); wing.rotation.z = side * 0.32; firefly.add(wing);
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.17, 6), dark);
    leg.position.set(side * 0.08, -0.06, 0.02); leg.rotation.z = side * 0.42; firefly.add(leg);
  }
  const glow = new THREE.PointLight(0xffc65b, 4.2, 5.2); glow.position.set(0, 0, 0.1); firefly.add(glow); scene.add(firefly);
  const halo = new THREE.Mesh(new THREE.SphereGeometry(0.42, 24, 16), new THREE.MeshBasicMaterial({ color: 0xffc85a, transparent: true, opacity: 0.09 }));
  firefly.add(halo);
  const motes = [];
  for (let i = 0; i < 26; i++) {
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.018 + (i % 3) * 0.009, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffd978, transparent: true, opacity: 0.75 }));
    scene.add(m); motes.push(m);
  }
  const distantLights = [];
  for (let i = 0; i < 18; i++) {
    const p = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8), gold);
    p.position.set(-5 + (i * 0.61) % 10, 0.2 + (i % 5) * 0.34, -4.2 - (i % 3) * 0.3); p.scale.setScalar(0.01); scene.add(p); distantLights.push(p);
  }
  const camera = cam(38);
  return {
    scene, camera,
    update(t) {
      const escape = smooth(range(t, 1.4, 4.8));
      const reveal = smooth(range(t, 6.2, 8.9));
      const x = -2.9 + escape * 5.2;
      const y = 1.15 + 0.32 * Math.sin(t * 1.7) + 0.35 * escape;
      firefly.position.set(x, y, 0.25 + escape * 0.6);
      firefly.rotation.z = 0.08 * Math.sin(t * 4.4);
      firefly.rotation.y = 0.18 * Math.sin(t * 2.2);
      glow.intensity = 2.4 + 2.4 * (0.5 + 0.5 * Math.sin(t * 5.5));
      halo.scale.setScalar(0.85 + 0.18 * Math.sin(t * 4.8));
      motes.forEach((m, i) => {
        const a = t * (0.8 + (i % 4) * 0.12) + i * Math.PI * 2 / motes.length;
        m.position.set(x + Math.cos(a) * (0.28 + (i % 5) * 0.11), y + Math.sin(a * 1.3) * (0.18 + (i % 3) * 0.08), 0.2 + Math.sin(a) * 0.22);
        m.scale.setScalar(0.3 + 0.7 * (0.5 + 0.5 * Math.sin(t * 5 + i)));
      });
      distantLights.forEach((p, i) => p.scale.setScalar(reveal * (0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t * 4 + i)))));
      const k = easeInOut(range(t, 0, 9.7));
      place(camera, [-0.2 + 0.25 * k, 1.75 + 0.06 * Math.sin(t * 0.7), 7.6 - 1.45 * k], [0.1 + 0.2 * escape, 1.0 + 0.12 * reveal, -0.4]);
      return { dof: { focus: 7.0 - 1.1 * k, aperture: 0.0022, maxblur: 0.007 }, bloom: 0.82, exposure: 0.92 };
    },
  };
}
export const SHOTS = [{ start: 0, end: DURATION, build: buildFireflyScene }];
