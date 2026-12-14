```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Voxel Harbor — Sailing Ship Calling At Harbor</title>
  <style>
    html, body { margin: 0; overflow: hidden; background: #000; }
    canvas { display: block; }
  </style>
</head>
<body>

<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"></script>

<script>
  if (!window.THREE) {
    document.body.innerHTML =
      '<div style="color:#fff;font-family:sans-serif;padding:24px;">Could not load Three.js from the CDN.</div>';
  } else {
    main();
  }

  function main() {
    const scene = new THREE.Scene();
    scene.fog = new THREE.Fog(0x99b6c3, 34, 170);

    const camera = new THREE.PerspectiveCamera(
      55,
      window.innerWidth / window.innerHeight,
      0.1,
      1000
    );

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    document.body.appendChild(renderer.domElement);

    // Shared voxel geometry
    const boxGeom = new THREE.BoxGeometry(1, 1, 1);
    const cylGeom = new THREE.CylinderGeometry(0.55, 0.55, 1.1, 8);
    const dummy = new THREE.Object3D();
    const materialCache = {};

    function mat(color, opts = {}) {
      if (!opts.transparent && !opts.emissive) {
        if (!materialCache[color]) {
          materialCache[color] = new THREE.MeshStandardMaterial({
            color: color,
            flatShading: true,
            roughness: 0.75,
            metalness: 0.02
          });
        }
        return materialCache[color];
      }

      const params = {
        color: color,
        flatShading: true,
        roughness: 0.75,
        metalness: 0.02
      };

      if (opts.transparent) {
        params.transparent = true;
        params.opacity = opts.opacity === undefined ? 0.5 : opts.opacity;
        params.depthWrite = false;
      }

      if (opts.emissive) {
        params.emissive = opts.emissive;
        params.emissiveIntensity =
          opts.emissiveIntensity === undefined ? 1 : opts.emissiveIntensity;
      }

      return new THREE.MeshStandardMaterial(params);
    }

    function addBox(parent, x, y, z, sx, sy, sz, color, opts = {}) {
      const mesh = new THREE.Mesh(boxGeom, mat(color, opts));
      mesh.position.set(x, y, z);
      mesh.scale.set(sx, sy, sz);
      mesh.castShadow = opts.castShadow !== false;
      mesh.receiveShadow = opts.receiveShadow !== false;
      parent.add(mesh);
      return mesh;
    }

    function instancedBoxes(parent, positions, defaultScale, color, opts = {}) {
      if (positions.length === 0) return null;

      const mesh = new THREE.InstancedMesh(
        boxGeom,
        mat(color, opts),
        positions.length
      );

      mesh.castShadow = opts.castShadow !== false;
      mesh.receiveShadow = opts.receiveShadow !== false;

      for (let i = 0; i < positions.length; i++) {
        const p = positions[i];
        dummy.position.set(p.x, p.y, p.z);
        dummy.scale.set(
          p.sx || defaultScale.x,
          p.sy || defaultScale.y,
          p.sz || defaultScale.z
        );
        dummy.rotation.set(p.rx || 0, p.ry || 0, p.rz || 0);
        dummy.updateMatrix();
        mesh.setMatrixAt(i, dummy.matrix);
      }

      mesh.instanceMatrix.needsUpdate = true;
      parent.add(mesh);
      return mesh;
    }

    // Sky gradient dome
    const skyGeo = new THREE.SphereGeometry(320, 32, 16);
    const skyPos = skyGeo.attributes.position;
    const skyColors = new Float32Array(skyPos.count * 3);

    const skyTop = new THREE.Color(0x4f799d);
    const skyMid = new THREE.Color(0x97b7c2);
    const skyBottom = new THREE.Color(0xb1c8bc);

    for (let i = 0; i < skyPos.count; i++) {
      const y = skyPos.getY(i) / 320;
      const c = new THREE.Color();

      if (y > 0.2) {
        c.copy(skyMid).lerp(skyTop, Math.min(1, (y - 0.2) / 0.8));
      } else if (y < -0.25) {
        c.copy(skyMid).lerp(skyBottom, Math.min(1, (-0.25 - y) / 0.35));
      } else {
        c.copy(skyMid);
      }

      skyColors[i * 3] = c.r;
      skyColors[i * 3 + 1] = c.g;
      skyColors[i * 3 + 2] = c.b;
    }

    skyGeo.setAttribute(
      "color",
      new THREE.Float32BufferAttribute(skyColors, 3)
    );

    scene.add(
      new THREE.Mesh(
        skyGeo,
        new THREE.MeshBasicMaterial({
          vertexColors: true,
          side: THREE.BackSide,
          fog: false
        })
      )
    );

    scene.background = new THREE.Color(0x9fbbbc);

    // Lights
    scene.add(new THREE.HemisphereLight(0xb9d7e6, 0x335460, 0.75));

    const sun = new THREE.DirectionalLight(0xffd6a5, 1.15);
    sun.position.set(-30, 38, 20);
    sun.castShadow = true;
    sun.shadow.camera.left = -42;
    sun.shadow.camera.right = 42;
    sun.shadow.camera.top = 42;
    sun.shadow.camera.bottom = -42;
    sun.shadow.camera.near = 1;
    sun.shadow.camera.far = 220;
    sun.shadow.mapSize.width = 2048;
    sun.shadow.mapSize.height = 2048;
    sun.shadow.bias = -0.0005;
    scene.add(sun);

    // Animated voxel water
    const waterData = [];
    const spacing = 1.2;

    for (let x = -30; x <= 30; x += spacing) {
      for (let z = -26; z <= 26; z += spacing) {
        waterData.push({ x, z });
      }
    }

    const water = new THREE.InstancedMesh(
      boxGeom,
      mat(0x31677b),
      waterData.length
    );
    water.castShadow = false;
    water.receiveShadow = true;
    scene.add(water);

    function waveAt(x, z, t) {
      return (
        Math.sin(t * 1.1 + x * 0.22 + z * 0.17) * 0.22 +
        Math.sin(t * 0.72 + x * 0.11 - z * 0.26) * 0.14 +
        Math.sin(t * 1.8 + x * 0.35 + z * 0.08) * 0.07
      );
    }

    function updateWater(t) {
      for (let i = 0; i < waterData.length; i++) {
        const p = waterData[i];
        dummy.position.set(p.x, -0.12 + waveAt(p.x, p.z, t), p.z);
        dummy.rotation.set(0, 0, 0);
        dummy.scale.set(spacing, 0.25, spacing);
        dummy.updateMatrix();
        water.setMatrixAt(i, dummy.matrix);
      }
      water.instanceMatrix.needsUpdate = true;
    }

    // Quay / dock platform
    const quay = new THREE.Group();
    scene.add(quay);

    const quayTiles = [];
    for (let x = -20; x < 0; x += 1.1) {
      for (let z = -14; z < 14; z += 1.1) {
        quayTiles.push({ x: x + 0.55, y: 2, z: z + 0.55 });
      }
    }

    instancedBoxes(
      quay,
      quayTiles,
      { x: 1.1, y: 1, z: 1.1 },
      0x9e9079,
      { castShadow: false, receiveShadow: true }
    );

    const quayWall = [];
    for (let z = -14; z < 14; z += 1.1) {
      quayWall.push({
        x: 0,
        y: 1.25,
        z: z + 0.55,
        sx: 1.2,
        sy: 2.5,
        sz: 1.1
      });
    }

    instancedBoxes(
      quay,
      quayWall,
      { x: 1.2, y: 2.5, z: 1.1 },
      0x7b705c,
      { castShadow: true, receiveShadow: true }
    );

    addBox(
      quay,
      -0.1,
      2.6,
      0,
      0.6,
      0.3,
      28,
      0xa8987c,
      { castShadow: true, receiveShadow: true }
    );

    // Bollards
    for (const bz of [-2.5, -1, 0, 1, 2.5]) {
      addBox(quay, 0.0, 2.7, bz, 0.7, 1.2, 0.7, 0x5d544a);
      addBox(quay, 0.0, 3.3, bz, 0.8, 0.2, 0.8, 0x6d6054);
    }

    // Foam along dock edge
    const dockFoam = new THREE.Group();
    scene.add(dockFoam);
    for (let z = -14; z < 14; z += 1.2) {
      addBox(
        dockFoam,
        0.7,
        0.1,
        z + 0.55,
        1.2,
        0.2,
        0.9,
        0xe9f3f2,
        { transparent: true, opacity: 0.35, castShadow: false, receiveShadow: false }
      );
    }

    // Harbor pier with lighthouse
    const pier = new THREE.Group();
    scene.add(pier);

    const pierTiles = [];
    for (let x = -2; x <= 17; x += 1.1) {
      for (let z = 13.6; z <= 16.4; z += 1.1) {
        pierTiles.push({ x: x + 0.55, y: 2, z: z + 0.55 });
      }
    }

    instancedBoxes(
      pier,
      pierTiles,
      { x: 1.1, y: 1, z: 1.1 },
      0x9c8d76,
      { castShadow: false, receiveShadow: true }
    );

    const pierWall = [];
    for (let x = -2; x <= 17; x += 1.1) {
      pierWall.push({ x: x + 0.55, y: 1.25, z: 13.45, sx: 1.1, sy: 2.5, sz: 0.5 });
      pierWall.push({ x: x + 0.55, y: 1.25, z: 16.55, sx: 1.1, sy: 2.5, sz: 0.5 });
    }

    instancedBoxes(
      pier,
      pierWall,
      { x: 1.1, y: 2.5, z: 0.5 },
      0x7d7261,
      { castShadow: true, receiveShadow: true }
    );

    const lighthouse = new THREE.Group();
    scene.add(lighthouse);

    const lx = 17.8, lz = 15.0, lbase = 2.5;

    addBox(lighthouse, lx, lbase + 0.6, lz, 2.4, 1.2, 2.4, 0x766b5d);

    let towerY = lbase + 1.5;
    for (let i = 0; i < 10; i++) {
      const s = 1.9 - i * 0.12;
      const col = i % 2 ? 0xe25b5b : 0xf3efdd;
      addBox(lighthouse, lx, towerY, lz, s, 0.65, s, col);
      towerY += 0.65;
    }

    const galleryY = towerY + 0.15;
    addBox(lighthouse, lx, galleryY, lz, 1.6, 0.25, 1.6, 0x3e3a36);

    const lanternY = galleryY + 1.0;
    addBox(lighthouse, lx, lanternY, lz, 1.15, 1.2, 1.15, 0x2f2d2a);
    addBox(
      lighthouse,
      lx,
      lanternY,
      lz,
      0.95,
      1.1,
      0.95,
      0xfff2bc,
      { emissive: 0xffd688, emissiveIntensity: 1.2, castShadow: false, receiveShadow: false }
    );
    addBox(lighthouse, lx, lanternY + 1.0, lz, 1.15, 0.3, 1.15, 0x724635);

    const lighthouseFlag = addBox(
      lighthouse,
      lx + 0.55,
      lanternY + 1.55,
      0,
      0.5,
      0.5,
      0.12,
      0xd55b3f,
      { castShadow: false }
    );

    const beamGroup = new THREE.Group();
    beamGroup.position.set(lx, lanternY, lz);
    scene.add(beamGroup);

    const beamMat = new THREE.MeshBasicMaterial({
      color: 0xffe9b8,
      transparent: true,
      opacity: 0.30,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      fog: false
    });

    const beam1 = new THREE.Mesh(boxGeom, beamMat);
    beam1.position.set(12, 0, 0);
    beam1.scale.set(24, 0.3, 0.3);
    beamGroup.add(beam1);

    const beam2 = new THREE.Mesh(boxGeom, beamMat);
    beam2.position.set(-12, 0, 0);
    beam2.scale.set(24, 0.3, 0.3);
    beamGroup.add(beam2);

    const lighthouseLight = new THREE.PointLight(0xffe4b1, 0.7, 35);
    lighthouseLight.position.set(lx, lanternY, lz);
    scene.add(lighthouseLight);

    // Warehouses
    function makeWarehouse(parent, x, z, w, d, h, color, roofColor) {
      const baseY = 2.5;

      addBox(parent, x, baseY + h / 2, z, w, h, d, color);
      addBox(parent, x, baseY + h + 0.2, z, w + 0.8, 0.4, d + 0.8, roofColor);
      addBox(parent, x, baseY + h + 0.45, z, w + 1.0, 0.25, d + 1.0, roofColor);

      const front = x + w / 2 + 0.05;

      for (let rz = -d / 2 + 1; rz <= d / 2 - 1; rz += 2) {
        for (let ry = 1.2; ry < h; ry += 1.6) {
          addBox(parent, front, baseY + ry, z + rz, 0.12, 0.9, 0.9, 0xf4ebdc);
        }
      }

      addBox(parent, front, baseY + 0.7, z, 0.12, 1.4, 1.0, 0x5c4230);
    }

    makeWarehouse(quay, -12, -11, 6, 6, 3.6, 0xddd3c2, 0x8b5533);
    makeWarehouse(quay, -7, -4, 4.5, 5, 5.4, 0x93a9bd, 0x353b45);
    makeWarehouse(quay, -12, 3, 6, 5, 3.2, 0xe3cbb7, 0x8f4f33);
    makeWarehouse(quay, -7, 8, 5, 5, 4.0, 0x9f7f5f, 0x5b3a2b);

    // Cargo crates and barrels
    function addCrate(parent, x, baseY, z, s, color) {
      addBox(parent, x, baseY + s / 2, z, s, s, s, color);
      addBox(
        parent,
        x,
        baseY + s / 2,
        z + 0.006,
        s * 0.65,
        s * 0.2,
        s * 0.65,
        0x6f543b,
        { castShadow: false }
      );
      addBox(
        parent,
        x,
        baseY + s / 2,
        z,
        s * 0.2,
        s * 1.04,
        s * 0.2,
        0x4f3b27,
        { castShadow: false }
      );
    }

    function addBarrel(parent, x, baseY, z, color) {
      const barrel = new THREE.Mesh(cylGeom, mat(color));
      barrel.position.set(x, baseY + 0.55, z);
      barrel.castShadow = true;
      barrel.receiveShadow = true;
      parent.add(barrel);

      addBox(parent, x, baseY + 0.25, z, 1.18, 0.08, 1.18, 0x4f3d2b, { castShadow: false });
      addBox(parent, x, baseY + 0.85, z, 1.18, 0.08, 1.18, 0x4f3d2b, { castShadow: false });
    }

    addCrate(quay, 2.0, 2.5, -8.0, 1.2, 0xb4875c);
    addCrate(quay, 0.6, 2.5, -8.8, 0.9, 0x9c7048);
    addCrate(quay, -1.0, 2.5, 4.0, 1.1, 0xb4875c);
    addCrate(quay, -3.5, 2.5, 2.0, 0.9, 0xa0754b);

    addBarrel(quay, -2.0, 2.5, 1.0, 0x6b5139);
    addBarrel(quay, -2.7, 2.5, 1.5, 0x6b5139);
    addBarrel(quay, -4.0, 2.5, 3.0, 0x72543f);

    // Crane near the dock
    const crane = new THREE.Group();
    crane.position.set(-2, 2.5, -9);
    scene.add(crane);

    addBox(crane, 0, 0.35, 0, 1.2, 0.7, 1.2, 0x6b5c4b);
    addBox(crane, 0, 1.4, 0, 0.6, 1.8, 0.6, 0x8f4b34);
    addBox(crane, 1.2, 2.4, 0, 2.4, 0.4, 0.5, 0xb3563c);
    addBox(crane, 2.6, 2.6, 0, 3.0, 0.4, 0.5, 0xb3563c);
    addBox(crane, 3.9, 2.2, 0, 0.35, 0.9, 0.35, 0x5b4b3a);
    addBox(crane, -0.8, 2.3, 0, 1.0, 0.6, 0.6, 0x4f463a);

    const craneCable = new THREE.BufferGeometry();
    craneCable.setAttribute(
      "position",
      new THREE.BufferAttribute(new Float32Array([
        2.1 + crane.position.x, 5.1, -9.0,
        2.0 + crane.position.x, 2.7, -9.0
      ]), 3)
    );

    const ropeMat = new THREE.LineBasicMaterial({ color: 0x624b33 });
    scene.add(new THREE.Line(craneCable, ropeMat));

    // Trees
    function makeTree(parent, x, baseY, z) {
      addBox(parent, x, baseY + 1.0, z, 0.3, 2.0, 0.3, 0x6a543c);
      addBox(parent, x, baseY + 2.4, z, 1.4, 1.4, 1.4, 0x3f7a45);
      addBox(parent, x + 0.8, baseY + 1.6, z + 0.4, 1.0, 1.0, 1.0, 0x3f7a45);
      addBox(parent, x - 0.6, baseY + 1.7, z - 0.3, 1.0, 1.0, 1.0, 0x3f7a45);
      addBox(parent, x, baseY + 3.2, z, 1.2, 1.0, 1.2, 0x3f7a45);
    }

    makeTree(quay, -17, 2.5, -12);
    makeTree(quay, -18, 2.5, 10);
    makeTree(quay, -15, 2.5, -2);

    // Distant voxel hills
    function makeHill(parent, x, z, h, color) {
      for (let i = 0; i < h; i++) {
        const s = 10 - i * 1.2;
        if (s <= 0) break;
        addBox(
          parent,
          x,
          i * 1.1 + 0.6,
          z,
          s,
          1.1,
          s,
          color,
          { castShadow: false, receiveShadow: true }
        );
      }
    }

    makeHill(scene, -22, 18, 7, 0x4f6f52);
    makeHill(scene, -22, -18, 6, 0x637f55);
    makeHill(scene, -30, 0, 8, 0x455c47);

    // Small dock people
    function makePerson(parent, color) {
      const g = new THREE.Group();
      parent.add(g);

      addBox(g, 0, 0.55, 0, 0.35, 0.7, 0.22, color, { castShadow: false });
      addBox(g, 0, 1.15, 0, 0.24, 0.24, 0.24, 0xf1d3b0, { castShadow: false });
      addBox(g, -0.14, 0.15, 0, 0.16, 0.35, 0.16, 0x3c3229, { castShadow: false });
      addBox(g, 0.14, 0.15, 0, 0.16, 0.35, 0.16, 0x3c3229, { castShadow: false });

      g.position.set(0, 2.5, 0);
      return g;
    }

    const people = [];
    people.push({ g: makePerson(quay, 0x2f638f), x: -1, z: -3, phase: 0, speed: 1.2 });
    people.push({ g: makePerson(quay, 0x9c3b3b), x: -3, z: 2, phase: 1, speed: 1.0 });
    people.push({ g: makePerson(quay, 0x2c6b53), x: -5, z: -9, phase: 2, speed: 1.4 });

    // Sailing ship
    const ship = new THREE.Group();
    ship.position.set(16, 0, 0);
    scene.add(ship);

    const hullProfile = [
      [-7.2, 1.2, 1.0],
      [-6.2, 1.6, 1.2],
      [-5.2, 2.2, 1.4],
      [-4.2, 2.8, 1.5],
      [-3.2, 3.3, 1.6],
      [-2.2, 3.7, 1.6],
      [-1.2, 3.9, 1.6],
      [ 0.0, 4.0, 1.6],
      [ 1.2, 3.9, 1.6],
      [ 2.2, 3.7, 1.6],
      [ 3.2, 3.3, 1.6],
      [ 4.2, 2.8, 1.5],
      [ 5.2, 2.3, 1.4],
      [ 6.2, 1.7, 1.2],
      [ 7.2, 1.2, 1.0]
    ];

    const hullDark = 0x432c20;
    const hullBrown = 0x7a5336;
    const deckColor = 0x9d7851;
    const woodColor = 0x6a4f36;
    const sailCream = 0xe6d9c0;
    const sailDull = 0xbf9f7c;

    for (const p of hullProfile) {
      const [px, pw, ph] = p;
      const col = ph < 1.3 ? hullDark : hullBrown;
      addBox(ship, px, 0.8, 0, 1.1, ph, pw, col);
    }

    addBox(ship, 0, 0.25, 0, 12.2, 0.5, 3.9, 0x332316);
    addBox(ship, 0, 1.25, 0, 12.4, 0.18, 4.0, 0x583c27, { castShadow: false });
    addBox(ship, 0, 1.65, 0, 12.6, 0.25, 3.8, deckColor);

    // Deck rails
    addBox(ship, 0, 2.0, 3.8, 12.6, 0.12, 0.12, woodColor, { castShadow: false });
    addBox(ship, 0, 2.0, -3.8, 12.6, 0.12, 0.12, woodColor, { castShadow: false });

    // Stern castle
    addBox(ship, 6.8, 1.65, 0, 2.2, 1.7, 3.2, 0x6f4b30);
    addBox(ship, 7.4, 2.2, 0, 1.4, 0.6, 2.4, 0x6f4b30);

    for (const z of [-0.8, 0, 0.8]) {
      addBox(ship, 7.9, 1.7, z, 0.1, 0.8, 0.6, 0xf1e2d0, { castShadow: false });
    }

    // Bow cap
    addBox(ship, -7.3, 0.8, 0, 1.0, 0.8, 1.2, hullBrown);
    addBox(ship, -7.3, 1.2, 0, 1.0, 0.5, 0.8, hullBrown);

    // Bowsprit
    addBox(ship, -10.0, 1.6, 0, 6.0, 0.25, 0.25, woodColor);
    addBox(ship, -9.2, 1.25, 0, 3.5, 0.35, 0.35, sailCream);

    // Mast helper
    function addMast(x, h) {
      addBox(ship, x, 1.8 + h / 2, 0, 0.25, h, 0.25, woodColor);
    }

    addMast(-4.5, 6.8);
    addMast(0, 7.6);
    addMast(3.5, 5.6);

    const yards = [
      { x: -4.5, y: 7.0, len: 5.2 },
      { x: 0, y: 8.4, len: 7.2 },
      { x: 3.5, y: 6.4, len: 4.4 }
    ];

    yards.forEach((yd) => {
      addBox(ship, yd.x, yd.y, 0, 0.25, 0.25, yd.len + 0.3, woodColor);
      addBox(ship, yd.x, yd.y - 0.55, 0, 0.42, 0.42, yd.len, sailCream);

      for (let z = -yd.len / 2 + 0.6; z < yd.len / 2; z += 1.0) {
        const bandColor = Math.floor(z / 1.2) % 2 === 0 ? sailDull : sailCream;
        addBox(ship, yd.x, yd.y - 0.55, z, 0.42, 0.15, 0.7, bandColor, { castShadow: false });
      }
    });

    // Some reefed sails to make the ship read clearly
    const sailBoxes = [];

    function addReefSail(x, y, len, height) {
      const sail = addBox(ship, x, y, 0, 0.12, height, len, sailCream, { castShadow: false });
      sailBoxes.push({ obj: sail, phase: 0 });
      addBox(ship, x, y, 0, 0.14, height * 0.35, len * 0.7, sailDull, { castShadow: false });
      addBox(ship, x, y - height * 0.5, 0, 0.12, 0.15, len, 0x87735e, { castShadow: false });
    }

    addReefSail(0, 5.7, 6.8, 2.8);
    addReefSail(-4.5, 5.1, 5.2, 2.2);
    addReefSail(3.5, 4.7, 4.2, 2.0);

    // Rigging
    const rigPts = [];
    function rig(a, b) {
      rigPts.push(a[0], a[1], a[2], b[0], b[1], b[2]);
    }

    rig([-13.2, 1.6, 0], [0, 9.4, 0]);
    rig([-13.2, 1.6, 0], [-4.5, 8.6, 0]);
    rig([0, 9.4, 0], [7.0, 1.8, 0]);

    yards.forEach((yd) => {
      rig([yd.x, yd.y, yd.len / 2], [yd.x - 0.4, 1.8, yd.len / 2 - 0.6]);
      rig([yd.x, yd.y, -yd.len / 2], [yd.x - 0.4, 1.8, -yd.len / 2 + 0.6]);
    });

    const rigGeom = new THREE.BufferGeometry();
    rigGeom.setAttribute("position", new THREE.Float32BufferAttribute(rigPts, 3));
    ship.add(new THREE.LineSegments(rigGeom, new THREE.LineBasicMaterial({ color: 0x4f3f2c })));

    // Ship cargo
    addCrate(ship, 2.0, 1.8, -1.0, 1.2, 0xc09a65);
    addCrate(ship, -1.5, 1.8, 1.2, 0.9, 0x9f734b);
    addBarrel(ship, 3.5, 1.8, 1.5, 0x6b5139);
    addBarrel(ship, 4.2, 1.8, -1.8, 0x6b5139);

    // Foam attached to ship hull sides
    const foamGroup = new THREE.Group();
    ship.add(foamGroup);

    for (const p of hullProfile) {
      const half = p[1] / 2;
      addBox(
        foamGroup,
        p[0],
        0.12,
        half + 0.2,
        1.1,
        0.28,
        0.55,
        0xeff4f2,
        { transparent: true, opacity: 0.35, castShadow: false, receiveShadow: false }
      );
      addBox(
        foamGroup,
        p[0],
        0.12,
        -half - 0.2,
        1.1,
        0.28,
        0.55,
        0xeff4f2,
        { transparent: true, opacity: 0.35, castShadow: false, receiveShadow: false }
      );
    }

    // Flags
    const flags = [];

    flags.push({
      obj: addBox(ship, 0.6, 9.8, 0, 0.7, 0.65, 0.1, 0xe3603a, { castShadow: false }),
      phase: 0
    });

    flags.push({
      obj: addBox(ship, -4.1, 8.7, 0, 0.55, 0.45, 0.1, 0x3683b3, { castShadow: false }),
      phase: 1.7
    });

    flags.push({
      obj: addBox(ship, 3.9, 7.5, 0, 0.55, 0.45, 0.1, 0x5b92a5, { castShadow: false }),
      phase: 3
    });

    flags.push({ obj: lighthouseFlag, phase: 2 });

    // Mooring ropes from dock bollards to ship bow
    const bowRopeL = new THREE.Object3D();
    bowRopeL.position.set(-7.0, 1.2, -1.2);
    ship.add(bowRopeL);

    const bowRopeR = new THREE.Object3D();
    bowRopeR.position.set(-7.0, 1.2, 1.2);
    ship.add(bowRopeR);

    function makeRope(parent, segments) {
      const geom = new THREE.BufferGeometry();
      const arr = new Float32Array((segments + 1) * 3);
      geom.setAttribute("position", new THREE.BufferAttribute(arr, 3));
      const line = new THREE.Line(geom, ropeMat);
      parent.add(line);
      return { line, arr, segments };
    }

    const ropeA = makeRope(scene, 20);
    const ropeB = makeRope(scene, 20);

    const ropeStartA = new THREE.Vector3(0.0, 3.1, -1.0);
    const ropeStartB = new THREE.Vector3(0.0, 3.1, 1.0);
    const ropeTmp = new THREE.Vector3();

    function updateRope(r, start, end) {
      for (let i = 0; i <= r.segments; i++) {
        const k = i / r.segments;
        ropeTmp.copy(start).lerp(end, k);
        ropeTmp.y += Math.sin(k * Math.PI) * 0.35;
        r.arr[i * 3] = ropeTmp.x;
        r.arr[i * 3 + 1] = ropeTmp.y;
        r.arr[i * 3 + 2] = ropeTmp.z;
      }
      r.line.geometry.attributes.position.needsUpdate = true;
    }

    // Birds
    const birds = [];

    function makeBird(cx, cz, h, radius, speed, phase) {
      const g = new THREE.Group();
      scene.add(g);

      addBox(g, 0, 0, 0, 0.7, 0.22, 0.35, 0xf5f5f3, { castShadow: false });
      addBox(g, 0.3, 0.05, 0, 0.2, 0.2, 0.2, 0xf3f3f3, { castShadow: false });

      const wing1 = addBox(g, 0, 0.05, 0.35, 0.3, 0.1, 0.6, 0xe4e4e4, { castShadow: false });
      const wing2 = addBox(g, 0, 0.05, -0.35, 0.3, 0.1, 0.6, 0xe4e4e4, { castShadow: false });

      birds.push({ g, wing1, wing2, cx, cz, h, radius, speed, phase });
    }

    makeBird(10, 2, 15, 9, 0.25, 0);
    makeBird(2, -6, 14, 10, 0.18, 2.1);
    makeBird(18, 12, 18, 8, 0.12, 4);

    // Clouds
    const clouds = [];

    function addCloud(x, y, z) {
      const g = new THREE.Group();
      g.position.set(x, y, z);

      const cloudOpts = { castShadow: false, receiveShadow: false };
      addBox(g, 0, 0, 0, 8, 2, 4, 0xf3f7f9, cloudOpts);
      addBox(g, 2, 1, 1, 5, 2, 3, 0xf3f7f9, cloudOpts);
      addBox(g, -3, 0.8, -1, 6, 2, 3, 0xf3f7f9, cloudOpts);
      addBox(g, 1, -0.4, 2, 4, 1.5, 3, 0xf3f7f9, cloudOpts);

      scene.add(g);
      clouds.push({ g, speed: 0.6 + Math.random() * 0.5 });
    }

    addCloud(-40, 16, -12);
    addCloud(30, 18, 10);
    addCloud(-20, 20, 22);
    addCloud(45, 14, -20);
    addCloud(0, 22, -30);

    // Simple custom orbit controls
    let target = new THREE.Vector3(12, 3.0, 2.0);
    let desiredTarget = target.clone();
    let radius = 32, desiredRadius = 32;
    let theta = 0.55, desiredTheta = theta;
    let phi = 0.88, desiredPhi = phi;
    let dragging = false;
    let panMode = false;
    let prevX = 0, prevY = 0;

    const camRight = new THREE.Vector3();
    const camUp = new THREE.Vector3();

    function applyControls() {
      theta += (desiredTheta - theta) * 0.12;
      phi += (desiredPhi - phi) * 0.12;
      radius += (desiredRadius - radius) * 0.12;
      target.lerp(desiredTarget, 0.12);

      phi = Math.max(0.12, Math.min(1.42, phi));
      radius = Math.max(6, Math.min(90, radius));

      desiredTarget.x = Math.max(-30, Math.min(35, desiredTarget.x));
      desiredTarget.z = Math.max(-30, Math.min(35, desiredTarget.z));
      desiredTarget.y = Math.max(0, Math.min(22, desiredTarget.y));

      const sx = Math.sin(phi) * Math.cos(theta);
      const sy = Math.cos(phi);
      const sz = Math.sin(phi) * Math.sin(theta);

      camera.position.set(
        target.x + sx * radius,
        target.y + sy * radius,
        target.z + sz * radius
      );
      camera.lookAt(target);
      camera.updateMatrixWorld();
    }

    const dom = renderer.domElement;

    dom.addEventListener("pointerdown", (e) => {
      dragging = true;
      panMode = e.button === 2 || e.shiftKey;
      prevX = e.clientX;
      prevY = e.clientY;
    });

    window.addEventListener("pointermove", (e) => {
      if (!dragging) return;

      const dx = e.clientX - prevX;
      const dy = e.clientY - prevY;
      prevX = e.clientX;
      prevY = e.clientY;

      if (panMode) {
        camera.updateMatrixWorld();
        camRight.setFromMatrixColumn(camera.matrixWorld, 0);
        camUp.setFromMatrixColumn(camera.matrixWorld, 1);
        desiredTarget.addScaledVector(camRight, -dx * 0.01 * desiredRadius);
        desiredTarget.addScaledVector(camUp, dy * 0.01 * desiredRadius);
      } else {
        desiredTheta -= dx * 0.0045;
        desiredPhi -= dy * 0.0045;
      }
    });

    window.addEventListener("pointerup", () => {
      dragging = false;
      panMode = false;
    });

    window.addEventListener("pointercancel", () => {
      dragging = false;
      panMode = false;
    });

    dom.addEventListener("wheel", (e) => {
      desiredRadius *= 1 + e.deltaY * 0.001;
      desiredRadius = Math.max(6, Math.min(90, desiredRadius));
      e.preventDefault();
    }, { passive: false });

    dom.addEventListener("contextmenu", (e) => e.preventDefault());

    window.addEventListener("resize", () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });

    applyControls();

    const clock = new THREE.Clock();

    function updateShip(t) {
      const w = waveAt(ship.position.x, ship.position.z, t);

      ship.position.y = -0.05 + w * 0.65;
      ship.rotation.x = Math.sin(t * 0.9 + ship.position.x * 0.2) * 0.035;
      ship.rotation.z = Math.sin(t * 0.7 + ship.position.x * 0.15) * 0.025;

      sailBoxes.forEach((s) => {
        s.obj.rotation.z = Math.sin(t * 2.1 + s.phase) * 0.03;
        s.obj.rotation.x = Math.sin(t * 1.7 + s.phase) * 0.02;
      });

      flags.forEach((f) => {
        f.obj.rotation.z = Math.sin(t * 3 + f.phase) * 0.25;
        f.obj.rotation.x = Math.sin(t * 2.5 + f.phase) * 0.12;
      });

      foamGroup.children.forEach((m, i) => {
        m.position.y = 0.12 + Math.sin(t * 3 + i * 0.4) * 0.04;
        m.scale.y = 0.28 + Math.sin(t * 2.5 + i) * 0.06;
      });

      ship.updateMatrixWorld(true);
    }

    function updateBirds(t) {
      for (const b of birds) {
        const p = t * b.speed + b.phase;
        b.g.position.x = b.cx + Math.cos(p) * b.radius;
        b.g.position.z = b.cz + Math.sin(p) * b.radius;
        b.g.position.y = b.h + Math.sin(p * 2) * 0.2;

        const dx = -Math.sin(p);
        const dz = Math.cos(p);
        b.g.rotation.y = Math.atan2(-dz, dx);

        const flap = Math.sin(t * 8 + b.phase) * 0.6;
        b.wing1.rotation.x = flap;
        b.wing2.rotation.x = -flap;
      }
    }

    function updatePeople(t) {
      for (const p of people) {
        const a = t * p.speed + p.phase;
        p.g.position.x = p.x + Math.sin(a) * 2;
        p.g.position.z = p.z;
        p.g.position.y = 2.5;
        p.g.rotation.y = Math.cos(a) * 0.6;
      }
    }

    function updateClouds(delta) {
      for (const cl of clouds) {
        cl.g.position.x += cl.speed * delta;
        if (cl.g.position.x > 70) cl.g.position.x = -70;
      }
    }

    function animate() {
      requestAnimationFrame(animate);

      const delta = clock.getDelta();
      const t = clock.elapsedTime;

      updateWater(t);
      updateShip(t);

      ship.updateMatrixWorld(true);
      bowRopeL.getWorldPosition(ropeTmp);
      updateRope(ropeA, ropeStartA, ropeTmp);

      bowRopeR.getWorldPosition(ropeTmp);
      updateRope(ropeB, ropeStartB, ropeTmp);

      updateBirds(t);
      updatePeople(t);
      updateClouds(delta);

      beamGroup.rotation.y = t * 0.28;

      applyControls();
      renderer.render(scene, camera);
    }

    animate();
  }
</script>
</body>
</html>
```