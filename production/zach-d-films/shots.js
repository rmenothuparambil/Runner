import * as THREE from 'three';
import { makeHuman } from './human.js';
import { cam, place, range, smooth, easeInOut, lerp } from './anim.js';

export const DURATION = 6.0;
export const CAPTIONS = [
  [0.15, 'MILO FINDS A STAR'],
  [2.05, 'A LITTLE SURPRISE'],
  [4.05, 'SHARE A SMILE', 5.8],
];
export const FADES = [];

function buildMiloScene({ makeStage }) {
  const scene = makeStage({ shadowSize: 3.2, sunDir: [-3, 6, 4], sun: 2.5 });

  // A friendly stylised 3D character built with the Zach D Films character rig.
  const milo = makeHuman('archer');
  milo.root.position.set(-0.18, 0, 0);
  milo.root.rotation.y = -0.12;
  milo.root.scale.setScalar(1.08);
  scene.add(milo.root);

  // A small colourful present with a hinged-looking lid.
  const boxMat = new THREE.MeshStandardMaterial({ color: 0xf05a73, roughness: 0.42, metalness: 0.02 });
  const lidMat = new THREE.MeshStandardMaterial({ color: 0xffc857, roughness: 0.38 });
  const ribbonMat = new THREE.MeshStandardMaterial({ color: 0x4fd1c5, roughness: 0.35 });
  const gift = new THREE.Group();
  gift.position.set(0.68, 0, 0.12);
  const base = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.42, 0.42), boxMat);
  base.position.y = 0.22;
  base.castShadow = base.receiveShadow = true;
  gift.add(base);
  const lidPivot = new THREE.Group();
  lidPivot.position.set(0, 0.43, -0.21);
  gift.add(lidPivot);
  const lid = new THREE.Mesh(new THREE.BoxGeometry(0.52, 0.09, 0.46), lidMat);
  lid.position.set(0, 0.045, 0.21);
  lid.castShadow = true;
  lidPivot.add(lid);
  const band = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.43, 0.435), ribbonMat);
  band.position.set(0, 0.22, 0);
  gift.add(band);
  const bow1 = new THREE.Mesh(new THREE.TorusGeometry(0.095, 0.025, 8, 20, Math.PI), ribbonMat);
  bow1.position.set(-0.06, 0.52, 0.12); bow1.rotation.z = 0.35; gift.add(bow1);
  const bow2 = bow1.clone(); bow2.position.x = 0.06; bow2.rotation.z = Math.PI - 0.35; gift.add(bow2);
  scene.add(gift);

  // A glowing golden star rises from the present.
  const starShape = new THREE.Shape();
  for (let i = 0; i < 10; i++) {
    const a = Math.PI / 2 + i * Math.PI / 5;
    const r = i % 2 === 0 ? 0.19 : 0.085;
    const x = Math.cos(a) * r, y = Math.sin(a) * r;
    if (i === 0) starShape.moveTo(x, y); else starShape.lineTo(x, y);
  }
  starShape.closePath();
  const starGeo = new THREE.ExtrudeGeometry(starShape, { depth: 0.055, bevelEnabled: true, bevelSegments: 3, steps: 1, bevelSize: 0.018, bevelThickness: 0.018 });
  const starMat = new THREE.MeshStandardMaterial({ color: 0xffd83d, emissive: 0xffa900, emissiveIntensity: 0.65, roughness: 0.28, metalness: 0.12 });
  const star = new THREE.Mesh(starGeo, starMat);
  star.castShadow = true;
  scene.add(star);
  const glow = new THREE.PointLight(0xffd36a, 0, 2.2);
  glow.position.set(0.65, 1.0, 0.45); scene.add(glow);

  // Small floating sparkles around the surprise.
  const sparkMat = new THREE.MeshBasicMaterial({ color: 0xfff1a6 });
  const sparkles = [];
  for (let i = 0; i < 9; i++) {
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.018 + (i % 3) * 0.006, 12, 8), sparkMat);
    scene.add(m); sparkles.push(m);
  }

  const camera = cam(34);
  return {
    scene, camera,
    update(t) {
      const reveal = smooth(range(t, 0.7, 1.45));
      const rise = smooth(range(t, 1.05, 2.25));
      const wave = smooth(range(t, 2.35, 3.1));
      const smile = smooth(range(t, 3.0, 4.1));
      lidPivot.rotation.x = -0.08 - reveal * 1.02;
      star.position.set(0.68, 0.53 + rise * 0.62 + Math.sin(t * 4.2) * 0.025, 0.37);
      star.rotation.set(0.05, t * 0.65, 0.08 + Math.sin(t * 2.5) * 0.08);
      star.scale.setScalar(0.25 + rise * 0.75);
      starMat.emissiveIntensity = 0.35 + rise * 0.8;
      glow.intensity = rise * 1.8;

      const armLift = wave * 0.95 + smile * 0.16;
      milo.setPose({
        spine: [0.015 * Math.sin(t * 2), 0, 0],
        chest: [0.025 * Math.sin(t * 2.4), 0, 0],
        neck: [-0.06 * reveal + 0.04 * smile, 0.16 * reveal, 0],
        head: [0.04 * Math.sin(t * 2.3), -0.12 * reveal + 0.08 * smile, 0],
        lSh: [-0.18 - armLift * 0.95, 0, 0.18],
        lEl: [-0.25 - wave * 0.55, 0, 0],
        rSh: [-0.12 - smile * 0.5, 0, -0.15],
        rEl: [-0.18, 0, 0],
        lHip: [0.025 * Math.sin(t * 2), 0, 0.06],
        rHip: [-0.025 * Math.sin(t * 2), 0, -0.06],
      });
      milo.setMouth(0.15 + smile * 0.7);
      milo.root.rotation.y = -0.12 + reveal * 0.12 + Math.sin(t * 1.4) * 0.025;

      sparkles.forEach((m, i) => {
        const a = t * 1.2 + i * Math.PI * 2 / sparkles.length;
        const r = 0.28 + (i % 3) * 0.07;
        m.position.set(0.68 + Math.cos(a) * r, 0.85 + rise * 0.3 + Math.sin(a * 1.3) * 0.22, 0.36 + Math.sin(a) * 0.12);
        m.scale.setScalar(rise * (0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t * 5 + i))));
      });

      const k = easeInOut(range(t, 0, 5.8));
      place(camera,
        [-0.02 + 0.08 * k, 1.52 + 0.025 * Math.sin(t * 0.8), 4.55 - 0.28 * k],
        [0.18, 1.03 + 0.08 * reveal, 0.08]);
      return { dof: { focus: 4.0, aperture: 0.0018, maxblur: 0.006 }, bloom: 0.48, exposure: 1.03 };
    },
  };
}

export const SHOTS = [{ start: 0, end: DURATION, build: buildMiloScene }];
