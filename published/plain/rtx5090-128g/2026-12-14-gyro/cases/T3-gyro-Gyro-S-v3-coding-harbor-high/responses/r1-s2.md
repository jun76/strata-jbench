```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Voxel Harbor — Sailing Ship Calling at Harbor</title>
  <style>
    html, body {
      margin: 0;
      height: 100%;
      overflow: hidden;
      background: #000;
    }
    canvas {
      display: block;
    }
    #info {
      position: absolute;
      top: 10px;
      left: 10px;
      padding: 8px 10px;
      border-radius: 6px;
      background: rgba(0, 0, 0, 0.45);
      color: #eaf6ff;
      font: 12px/1.3 monospace;
      pointer-events: none;
    }
  </style>
</head>
<body>
  <div id="info">drag to orbit • wheel to zoom • double-click to reset</div>

  <script type="importmap">
    {
      "imports": {
        "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
        "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
      }
    }
  </script>

  <script type="module">
    import * as THREE from "three";
    import { OrbitControls } from "three/addons/controls/OrbitControls.js";

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    document.body.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    const skyColor = new THREE.Color(0x8bb7d6);
    scene.background = skyColor;
    scene.fog = new THREE.Fog(skyColor, 55, 185);

    const camera = new THREE.PerspectiveCamera(
      55,
      window.innerWidth / window.innerHeight,
      0.1,
      350
    );
    camera.position.set(32, 24, 48);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.target.set(-8, 3.5, 0);
    controls.enableDamping = true;
    controls.dampingFactor = 0.06;
    controls.minDistance = 10;
    controls.maxDistance = 160;
    controls.maxPolarAngle = Math.PI * 0.49;
    controls.update();
    controls.saveState();

    renderer.domElement.addEventListener("dblclick", () => controls.reset());
    window.addEventListener("resize", () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });

    const boxGeo = new THREE.BoxGeometry(1, 1, 1);

    function mat(color, opts = {}) {
      return new THREE.MeshStandardMaterial({
        color,
        roughness: 0.95,
        metalness: 0.04,
        flatShading: true,
        ...opts
      });
    }

    function addVoxel(parent, x, y, z, sx, sy, sz, material, cast = true, receive = true) {
      const mesh = new THREE.Mesh(boxGeo, material);
      mesh.position.set(x, y, z);
      mesh.scale.set(sx, sy, sz);
      mesh.castShadow = cast;
      mesh.receiveShadow = receive;
      parent.add(mesh);
      return mesh;
    }

    function addLineBox(parent, from, to, thickness, material, cast = true) {
      const dir = to.clone().sub(from);
      const len = dir.length();
      if (len < 1e-5) return null;
      dir.normalize();

      const mesh = new THREE.Mesh(boxGeo, material);
      mesh.position.copy(from).add(to).multiplyScalar(0.5);
      mesh.scale.set(thickness, len, thickness);
      mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
      mesh.castShadow = cast;
      mesh.receiveShadow = false;
      parent.add(mesh);
      return mesh;
    }

    // ---------- Materials ----------
    const deepWaterMat = mat(0x245d70);
    const waveMat = mat(0xffffff, { roughness: 0.8, metalness: 0.05 });

    const dockStoneMat = mat(0x766457);
    const dockTopMat = mat(0x9b8366);
    const dockWoodMat = mat(0x6f4c32);
    const pilingMat = mat(0x553828);
    const ironMat = mat(0x343c44);

    const landMat = mat(0x8a806c);
    const rockMat = mat(0x6a5a4d);
    const rockMat2 = mat(0x7b695b);

    const hullMat = mat(0x3d4a56);
    const hullUpperMat = mat(0x28313c);
    const deckMat = mat(0x8b6342);
    const mastMat = mat(0x624633);
    const sailMat = mat(0xf3e9c8, { roughness: 0.85 });
    const rigMat = mat(0x25201a);
    const ropeMat = mat(0x352618);

    const crateMat = mat(0x8d5f3c);
    const crateMat2 = mat(0x7a5234);
    const barrelMat = mat(0x93643f);
    const craneMat = mat(0x6a432f);

    const wallMat1 = mat(0xe5d4b5);
    const wallMat2 = mat(0xd0b99b);
    const wallMat3 = mat(0xc0a17d);
    const roofMat1 = mat(0xb3433a);
    const roofMat2 = mat(0x4d6775);
    const roofMat3 = mat(0x2f5563);
    const chimneyMat = mat(0x4f3629);
    const lampMat = mat(0x22272f);
    const lampGlowMat = mat(0xfff3c2, { emissive: 0xffd382, emissiveIntensity: 1.1 });

    // ---------- Lights ----------
    const hemi = new THREE.HemisphereLight(0xb7d9f0, 0x3c4f59, 0.75);
    scene.add(hemi);

    const sun = new THREE.DirectionalLight(0xffd795, 1.35);
    sun.position.set(62, 90, 45);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.near = 1;
    sun.shadow.camera.far = 260;
    sun.shadow.camera.left = -95;
    sun.shadow.camera.right = 95;
    sun.shadow.camera.top = 95;
    sun.shadow.camera.bottom = -95;
    sun.shadow.bias = -0.0007;
    scene.add(sun);

    const ambient = new THREE.AmbientLight(0xffffff, 0.18);
    scene.add(ambient);

    // ---------- Ocean ----------
    addVoxel(scene, 0, -1.1, 0, 200, 2.2, 200, deepWaterMat, false, false);

    const waveData = [];
    for (let x = -60; x <= 60; x += 5) {
      for (let z = -45; z <= 45; z += 5) {
        waveData.push({
          x,
          z,
          phase: Math.random() * Math.PI * 2,
          amp: Math.random() * 0.10
        });
      }
    }

    const waveMesh = new THREE.InstancedMesh(boxGeo, waveMat, waveData.length);
    waveMesh.castShadow = false;
    waveMesh.receiveShadow = false;
    waveMesh.frustumCulled = false;
    scene.add(waveMesh);

    const tmpColor = new THREE.Color();
    for (let i = 0; i < waveData.length; i++) {
      const d = waveData[i];
      const shoreDist = Math.max(0, Math.abs(d.x + 10) - 24);
      const shipDist = Math.hypot(d.x + 10, d.z);

      if (shoreDist < 4 && Math.random() < 0.28) {
        tmpColor.setHex(0xa6d6df);
      } else if (shipDist < 12 && Math.random() < 0.22) {
        tmpColor.setHex(0x93cad2);
      } else if (Math.random() < 0.22) {
        tmpColor.setHex(0x234f63);
      } else {
        tmpColor.setHex(0x31768f);
      }
      waveMesh.setColorAt(i, tmpColor);
    }
    if (waveMesh.instanceColor) waveMesh.instanceColor.needsUpdate = true;

    // ---------- Harbor land behind dock ----------
    const land = new THREE.Group();
    scene.add(land);
    addVoxel(land, -52, 1, 0, 22, 2, 36, landMat, false, true);

    function addBuilding(parent, x, z, sx, sy, sz, wall, roof, bottomY, chimney = false) {
      addVoxel(parent, x, bottomY + sy / 2, z, sx, sy, sz, wall);
      addVoxel(parent, x, bottomY + sy + 0.3, z, sx + 1.1, 0.6, sz + 1.1, roof);
      if (chimney) {
        addVoxel(parent, x + sx * 0.22, bottomY + sy + 1.0, z + sz * 0.2, 0.5, 0.9, 0.5, chimneyMat);
      }
    }

    addBuilding(land, -54, -9, 6, 3.4, 6, wallMat1, roofMat1, 2.0, true);
    addBuilding(land, -57, 6, 7, 3.6, 7, wallMat2, roofMat2, 2.0, false);
    addBuilding(land, -51, -2, 4, 2.8, 4, wallMat3, roofMat3, 2.0, true);

    // ---------- Dock ----------
    const dock = new THREE.Group();
    scene.add(dock);
    const dockTopY = 2.1;

    addVoxel(dock, -36, 0.9, 0, 16, 1.8, 24, dockStoneMat, false, true);
    addVoxel(dock, -36, dockTopY - 0.15, 0, 15.5, 0.3, 23, dockTopMat);

    for (let z = -12; z <= 12; z += 4) {
      addVoxel(dock, -27.8, 0.75, z, 0.6, 1.5, 0.6, pilingMat);
    }

    for (const z of [-8, 0, 8]) {
      addVoxel(dock, -28.4, dockTopY + 0.35, z, 0.7, 0.7, 0.7, ironMat);
    }

    // Dock lamps
    for (const z of [-12, 12]) {
      addVoxel(dock, -28.2, 2.7, z, 0.22, 2.0, 0.22, lampMat);
      addVoxel(dock, -28.2, 3.75, z, 0.4, 0.35, 0.4, lampGlowMat, false, false);
    }

    // Dock warehouses
    addBuilding(dock, -40, -7, 7, 5.0, 8, wallMat1, roofMat1, dockTopY, true);
    addBuilding(dock, -40, 5, 7, 4.4, 7, wallMat2, roofMat2, dockTopY, false);
    addBuilding(dock, -34, -11, 6, 2.8, 6, wallMat3, roofMat3, dockTopY, true);

    // Cargo near the edge
    const barrelGeo = new THREE.CylinderGeometry(0.9, 0.9, 2.2, 8);
    function addBarrel(parent, x, z) {
      const m = new THREE.Mesh(barrelGeo, barrelMat);
      m.position.set(x, dockTopY + 1.1, z);
      m.castShadow = true;
      m.receiveShadow = true;
      parent.add(m);
    }

    addBarrel(dock, -30, -6);
    addBarrel(dock, -32, 7);
    addBarrel(dock, -35, -10);

    addVoxel(dock, -32, dockTopY + 1.0, -3, 2, 2, 2, crateMat);
    addVoxel(dock, -33, dockTopY + 1.2, 4, 2.4, 2.4, 2.4, crateMat2);
    addVoxel(dock, -36, dockTopY + 1.5, -10, 3, 3, 3, crateMat);
    addVoxel(dock, -35, dockTopY + 0.9, 8, 1.8, 1.8, 1.8, crateMat2);

    // Crane loading cargo over the gap
    addVoxel(dock, -30, dockTopY + 1.15, -8, 0.6, 2.2, 0.6, craneMat);
    addLineBox(dock, new THREE.Vector3(-30, dockTopY + 2.15, -8), new THREE.Vector3(-24, dockTopY + 2.15, -8), 0.35, craneMat);
    addLineBox(dock, new THREE.Vector3(-24, dockTopY + 2.15, -8), new THREE.Vector3(-24, dockTopY + 1.6, -8), 0.08, ropeMat);
    addVoxel(dock, -24, dockTopY + 0.9, -8, 1.8, 1.6, 1.8, crateMat);

    // ---------- Lighthouse ----------
    const lighthouse = new THREE.Group();
    lighthouse.position.set(36, 0, 0);
    scene.add(lighthouse);

    addVoxel(lighthouse, -2, 1.4, 0, 10, 2.8, 12, rockMat);
    addVoxel(lighthouse, 5, 1.2, 5, 7, 2.4, 6, rockMat2);
    addVoxel(lighthouse, 2, 1.0, -6, 7, 2, 5, rockMat);
    addVoxel(lighthouse, 8, 1.0, -8, 6, 2, 5, rockMat2);

    const towerWhite = mat(0xf1e6d1);
    const towerRed = mat(0xb0423a);
    const towerDark = mat(0x2f343b);
    const lanternMat = mat(0xfff3c2, { emissive: 0xffe08a, emissiveIntensity: 1.2 });

    addVoxel(lighthouse, 0, 3.4, 0, 3, 1.4, 3, dockStoneMat);

    for (let i = 0; i < 6; i++) {
      addVoxel(lighthouse, 0, 4.2 + i * 1.8, 0, 2.6, 1.6, 2.6, i % 2 ? towerWhite : towerRed);
    }

    addVoxel(lighthouse, 0, 14.1, 0, 3.2, 0.5, 3.2, towerDark);
    addVoxel(lighthouse, 0, 15.2, 0, 2.1, 1.4, 2.1, lanternMat, false, false);
    addVoxel(lighthouse, 0, 16.3, 0, 2.6, 0.6, 2.6, towerDark);
    addVoxel(lighthouse, 0, 17.2, 0, 0.6, 0.5, 0.6, towerDark);

    const beacon = new THREE.PointLight(0xffe09a, 1.8, 55);
    beacon.position.set(0, 15.3, 0);
    beacon.castShadow = false;
    lighthouse.add(beacon);

    // ---------- Sailing Ship ----------
    const ship = new THREE.Group();
    ship.position.set(-10, 0.1, 0);
    scene.add(ship);

    // Hull lower + bow
    addVoxel(ship, 0, 1.2, 0, 18, 2.4, 6.0, hullMat);
    addVoxel(ship, -11, 1.3, 0, 6, 2.6, 5.0, hullMat);

    // Hull upper + bow upper
    addVoxel(ship, 0, 2.5, 0, 24, 1.3, 6.6, hullUpperMat);
    addVoxel(ship, -11, 2.4, 0, 6, 1.3, 5.6, hullUpperMat);

    // Deck and bow cap
    addVoxel(ship, 0, 3.05, 0, 24, 0.3, 6.2, deckMat);
    addVoxel(ship, -13, 3.0, 0, 3, 0.3, 5.0, deckMat);

    // Stern cabin
    addVoxel(ship, 7, 4.2, 0, 5, 2.2, 6.6, mat(0x9b704c));
    addVoxel(ship, 7, 5.5, 0, 6, 0.6, 7.6, roofMat1);

    // Cargo on deck
    addVoxel(ship, 2, 3.95, 2, 1.8, 1.5, 1.8, crateMat);
    addVoxel(ship, -2, 3.65, -2, 1.2, 0.8, 1.2, crateMat2);
    addVoxel(ship, 4, 3.55, -2, 1.0, 0.6, 1.0, crateMat);

    // Masts
    addVoxel(ship, -6, 6.05, 0, 0.45, 5.6, 0.45, mastMat);
    addVoxel(ship, 0, 6.75, 0, 0.55, 8.5, 0.55, mastMat);
    addVoxel(ship, 11, 6.25, 0, 0.45, 6.0, 0.45, mastMat);

    // Yards
    addVoxel(ship, -6, 7.3, 0, 0.25, 0.35, 7.8, mastMat);
    addVoxel(ship, 0, 9.5, 0, 0.30, 0.35, 9.2, mastMat);
    addVoxel(ship, 11, 7.8, 0, 0.25, 0.35, 5.8, mastMat);

    // Sails
    addVoxel(ship, -6, 4.8, 0, 0.25, 3.0, 7.4, sailMat);
    addVoxel(ship, 0, 6.8, 0, 0.30, 5.0, 9.0, sailMat);
    addVoxel(ship, 11, 6.1, 0, 0.25, 2.4, 5.6, sailMat);

    // Flag
    addVoxel(ship, 0, 11.3, 0.4, 0.10, 1.4, 0.6, mat(0xc03c35), false, false);

    // Rigging
    addLineBox(ship, new THREE.Vector3(-6, 3.25, -2.2), new THREE.Vector3(-6, 8.75, 0), 0.07, rigMat, false);
    addLineBox(ship, new THREE.Vector3(-6, 3.25,  2.2), new THREE.Vector3(-6, 8.75, 0), 0.07, rigMat, false);
    addLineBox(ship, new THREE.Vector3(-14, 3.1, 0), new THREE.Vector3(-6, 8.75, 0), 0.07, rigMat, false);

    addLineBox(ship, new THREE.Vector3(0, 3.25, -2.6), new THREE.Vector3(0, 10.95, 0), 0.08, rigMat, false);
    addLineBox(ship, new THREE.Vector3(0, 3.25,  2.6), new THREE.Vector3(0, 10.95, 0), 0.08, rigMat, false);
    addLineBox(ship, new THREE.Vector3(-14, 3.1, 0), new THREE.Vector3(0, 10.95, 0), 0.07, rigMat, false);
    addLineBox(ship, new THREE.Vector3(0, 10.95, 0), new THREE.Vector3(11, 9.25, 0), 0.07, rigMat, false);

    addLineBox(ship, new THREE.Vector3(11, 3.25, -2.0), new THREE.Vector3(11, 9.25, 0), 0.07, rigMat, false);
    addLineBox(ship, new THREE.Vector3(11, 3.25,  2.0), new THREE.Vector3(11, 9.25, 0), 0.07, rigMat, false);
    addLineBox(ship, new THREE.Vector3(11, 9.25, 0), new THREE.Vector3(12.5, 3.25, 0), 0.07, rigMat, false);

    // Mooring rope from ship bow to dock bollard
    const ropeSegments = 14;
    const ropeMesh = new THREE.InstancedMesh(boxGeo, ropeMat, ropeSegments);
    ropeMesh.castShadow = true;
    ropeMesh.receiveShadow = false;
    ropeMesh.frustumCulled = false;
    scene.add(ropeMesh);

    const ropeUp = new THREE.Vector3(0, 1, 0);
    const ropeFrom = new THREE.Vector3();
    const ropeTo = new THREE.Vector3(-28.4, dockTopY + 0.2, 0);
    const ropeP0 = new THREE.Vector3();
    const ropeP1 = new THREE.Vector3();
    const ropeDir = new THREE.Vector3();
    const dummy = new THREE.Object3D();

    function ropePoint(t, out) {
      out.copy(ropeFrom).lerp(ropeTo, t);
      out.y += -0.25 * Math.sin(Math.PI * t);
    }

    // ---------- Buoys ----------
    const buoyMat1 = mat(0xb8453a);
    const buoyMat2 = mat(0xe8b14b);
    const buoys = [];

    function addBuoy(x, z, color) {
      const g = new THREE.Group();
      g.position.set(x, 0, z);
      addVoxel(g, 0, 0.15, 0, 0.8, 0.7, 0.8, color);
      addVoxel(g, 0, 0.55, 0, 0.5, 0.5, 0.5, mat(0xffffff), false, false);
      g.userData.phase = Math.random() * Math.PI * 2;
      buoys.push(g);
      scene.add(g);
    }

    addBuoy(12, -6, buoyMat1);
    addBuoy(-4, -8, buoyMat2);
    addBuoy(22, 14, buoyMat1);

    // ---------- Clouds ----------
    const cloudMat = mat(0xeef7f3, { roughness: 1 });

    function addCloud(x, y, z, s) {
      const g = new THREE.Group();
      g.position.set(x, y, z);
      g.userData.speed = Math.random() * 1.2 + 0.5;
      addVoxel(g, -1.6 * s, 0, 0, 3.0 * s, 1.1 * s, 2.6 * s, cloudMat, false, false);
      addVoxel(g, 1.4 * s, 0.5 * s, -0.4 * s, 2.4 * s, 1.4 * s, 2.2 * s, cloudMat, false, false);
      addVoxel(g, 0.2 * s, -0.2 * s, 1.2 * s, 1.6 * s, 1.1 * s, 1.5 * s, cloudMat, false, false);
      scene.add(g);
      return g;
    }

    const clouds = [addCloud(-28, 27, 20, 2.2), addCloud(18, 31, -18, 2.8)];

    // ---------- Animation ----------
    const clock = new THREE.Clock();
    let elapsed = 0;

    function animate() {
      requestAnimationFrame(animate);

      const dt = Math.min(clock.getDelta(), 0.1);
      elapsed += dt;
      const t = elapsed;

      // Ship rocking
      ship.position.x = -10 + Math.sin(t * 0.28) * 0.08;
      ship.position.y = 0.1 + Math.sin(t * 1.1) * 0.10;
      ship.rotation.x = Math.sin(t * 0.65) * 0.022;
      ship.rotation.z = Math.cos(t * 0.55) * 0.032;
      ship.updateMatrixWorld();

      // Mooring rope update
      ropeFrom.set(-14, 3.15, 0).applyMatrix4(ship.matrixWorld);
      for (let i = 0; i < ropeSegments; i++) {
        const t0 = i / (ropeSegments - 1);
        const t1 = (i + 1) / (ropeSegments - 1);
        ropePoint(t0, ropeP0);
        ropePoint(t1, ropeP1);
        ropeDir.copy(ropeP1).sub(ropeP0);
        const len = ropeDir.length();
        ropeDir.normalize();
        dummy.position.copy(ropeP0).add(ropeP1).multiplyScalar(0.5);
        dummy.scale.set(0.18, len, 0.18);
        dummy.quaternion.setFromUnitVectors(ropeUp, ropeDir);
        dummy.updateMatrix();
        ropeMesh.setMatrixAt(i, dummy.matrix);
      }
      ropeMesh.instanceMatrix.needsUpdate = true;

      // Waves
      for (let i = 0; i < waveData.length; i++) {
        const d = waveData[i];
        const y = -0.28 + Math.sin(d.x * 0.13 + t * 1.2 + d.phase) * 0.16
                             + Math.cos(d.z * 0.11 + t * 0.9 + d.phase) * 0.16 + d.amp;
        dummy.position.set(d.x, y, d.z);
        dummy.rotation.set(0, d.phase * 0.05, 0);
        dummy.scale.set(5.1, 1.1 + Math.sin(t * 0.8 + d.phase) * 0.08, 5.1);
        dummy.updateMatrix();
        waveMesh.setMatrixAt(i, dummy.matrix);
      }
      waveMesh.instanceMatrix.needsUpdate = true;

      // Buoys bobbing
      for (const b of buoys) {
        b.position.y = Math.sin(t * 1.2 + b.userData.phase) * 0.08;
        b.rotation.z = Math.sin(t * 0.8 + b.userData.phase) * 0.12;
      }

      // Cloud drift
      for (const c of clouds) {
        c.position.x += c.userData.speed * dt;
        if (c.position.x > 90) c.position.x = -90;
      }

      // Lighthouse beacon pulse
      beacon.intensity = 1.5 + Math.sin(t * 2.0) * 0.7;

      controls.update();
      renderer.render(scene, camera);
    }

    animate();
  </script>
</body>
</html>
```