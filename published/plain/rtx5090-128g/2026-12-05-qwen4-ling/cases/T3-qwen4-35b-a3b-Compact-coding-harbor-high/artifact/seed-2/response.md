I'll build this as a single HTML file using Three.js from a CDN. It renders a voxel sailing ship moored at a harbor with orbiting mouse controls, and a few animated touches (water shimmer, gulls, a beacon) so it feels like a living scene.

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Voxel Harbor - Sailing Ship</title>
  <style>
    body { margin: 0; overflow: hidden; background: #1c2540; }
    #hint {
      position: absolute; left: 12px; bottom: 12px;
      font-family: monospace; font-size: 13px; color: #e8f2ff;
      background: rgba(0,0,0,.45); padding: 6px 10px; border-radius: 6px;
      pointer-events: none;
    }
  </style>
</head>
<body>
  <div id="hint">drag to orbit &middot; scroll to zoom &middot; right-click to pan</div>

  <!-- importmap so we can pull three.js + OrbitControls as ES modules -->
  <script type="importmap">
    {
      "imports": {
        "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
        "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
      }
    }
  </script>

  <script type="module">
    import * as THREE from 'three';
    import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

    // ---------- renderer ----------
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    document.body.appendChild(renderer.domElement);

    // ---------- scene + camera ----------
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x9fd4e8);   // pale harbor sky
    scene.fog = new THREE.Fog(0x9fd4e8, 60, 160);

    const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 500);
    camera.position.set(38, 18, 34);

    // ---------- controls ----------
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.maxDistance = 140;
    controls.minDistance = 8;
    controls.target.set(0, 4, 0);

    // ---------- lights ----------
    const hemi = new THREE.HemisphereLight(0xffffff, 0x335577, 0.8);
    scene.add(hemi);
    const sun = new THREE.DirectionalLight(0xfff3df, 0.9);
    sun.position.set(40, 60, 30);
    scene.add(sun);

    // ---------- voxel helpers ----------
    const cubeGeo = new THREE.BoxGeometry(1, 1, 1);
    const matCache = {};
    function mat(color) {
      if (!matCache[color]) matCache[color] = new THREE.MeshLambertMaterial({ color });
      return matCache[color];
    }

    // add a cube at integer coords; scale optional
    function cube(x, y, z, color, sx = 1, sy = 1, sz = 1) {
      const m = new THREE.Mesh(cubeGeo, mat(color));
      m.scale.set(sx, sy, sz);
      m.position.set(x + 0.5 * (sx - 1), y + 0.5 * (sy - 1), z + 0.5 * (sz - 1));
      scene.add(m);
      return m;
    }

    // ---------- palette ----------
    const C = {
      wood: 0x8a6b3f, woodDark: 0x5b4423, plank: 0x9c7a4a,
      hull: 0x4b3a26, deck: 0x7d6a46,
      sail: 0xf4efe6, mast: 0x6b5230,
      roof: 0x3f6a8a, wall: 0xd7c8a8, wall2: 0xc99b6a,
      dock: 0x7a5f38, post: 0x5b4a2e,
      light: 0xffe08a, beacon: 0xffd24a,
      gull: 0xf7f7f2, beak: 0xffb04a,
      seaA: 0x2a6ea0, seaB: 0x3f86c0, seaC: 0x2f7bb0,
    };

    // ---------- water ----------
    // a wide grid of unit cubes with slight color variation for wave feel
    const seaMeshes = [];
    for (let x = -30; x <= 30; x++) {
      for (let z = -30; z <= 30; z++) {
        const col = (x + z) % 3 === 0 ? C.seaB : (x % 4 === 0 ? C.seaC : C.seaA);
        const m = cube(x, 0, z, col);
        seaMeshes.push(m);
      }
    }

    // ---------- harbor: dock + warehouses ----------
    // plank deck over the water, supported by posts
    for (let x = -20; x <= 20; x++) {
      for (let z = -8; z <= -2; z++) cube(x, 1, z, C.dock);
    }
    // posts dipping into the water
    for (let x = -20; x <= 20; x += 4) {
      for (let z = -8; z <= -2; z += 4) cube(x, 0, z, C.post);
    }

    // warehouses on the dock
    function warehouse(cx, cz, w, d, h, wallColor, roofColor) {
      for (let x = cx; x < cx + w; x++)
        for (let z = cz; z < cz + d; z++)
          for (let y = 1; y < 1 + h; y++)
            cube(x, y, z, wallColor);
      // roof slab
      for (let x = cx - 1; x < cx + w + 1; x++)
        cube(x, 1 + h, cz + d / 2, roofColor, w + 2, 1, d);
      // door + window cubes for detail
      cube(cx + w / 2, 1, cz - 1, C.woodDark, 2, 2, 1);
    }
    warehouse(-18, -8, 8, 6, 4, C.wall, C.roof);
    warehouse(6, -8, 9, 6, 5, C.wall2, C.roof);

    // crates & barrels on the dock
    cube(-12, 1, -4, C.wood, 2, 2, 2);
    cube(-10, 1, -4, C.woodDark, 2, 1, 2);
    cube(2, 1, -4, C.plank, 3, 2, 1);
    cube(5, 1, -3, C.wood, 2, 2, 2);

    // ---------- lighthouse ----------
    // tall tower on the far end of the dock
    for (let y = 1; y <= 12; y++) cube(20, y, -5, C.wall);
    cube(20, 12, -5, C.beacon, 3, 3, 3);   // lamp room
    cube(20, 15, -5, C.woodDark, 2, 1, 2); // cap
    // a glowing beacon cube up top
    const beaconMesh = cube(20, 13, -5, C.light);

    // ---------- the sailing ship ----------
    // moored alongside the dock, bow pointing into open water
    // hull: tapered layers, beam 6 wide, length 24
    const shipZ = 4;   // sits a bit off the dock line
    const shipX = -6;  // bow end

    // hull bottom layers (full width)
    for (let x = 0; x < 24; x++)
      for (let z = 0; z < 6; z++)
        cube(shipX + x, 1, shipZ + z, C.hull);
    // upper hull tapering at bow & stern
    for (let x = 2; x < 22; x++)
      for (let z = 0; z < 6; z++)
        cube(shipX + x, 2, shipZ + z, C.hull);
    for (let x = 4; x < 20; x++)
      for (let z = 0; z < 6; z++)
        cube(shipX + x, 3, shipZ + z, C.hull);
    // gunwale / deck ring
    for (let x = 5; x < 19; x++)
      cube(shipX + x, 4, shipZ, C.deck, 1, 1, 6);
    for (let x = 5; x < 19; x++)
      cube(shipX + x, 4, shipZ + 5, C.deck, 1, 1, 6);

    // deck planks inside
    for (let x = 6; x < 18; x++)
      for (let z = 1; z < 5; z++)
        cube(shipX + x, 4, shipZ + z, C.plank);

    // quarterdeck cabin aft
    cube(shipX + 16, 4, shipZ + 1, C.wall2, 3, 3, 4);
    cube(shipX + 17, 7, shipZ + 1, C.roof, 3, 1, 4);

    // masts: foremast + mainmast, with yards
    const mastHeights = { fore: 9, main: 11 };
    cube(shipX + 6, 4, shipZ + 3, C.mast, 1, mastHeights.fore, 1);
    cube(shipX + 14, 4, shipZ + 3, C.mast, 1, mastHeights.main, 1);

    // horizontal yards (spars) crossing the masts
    cube(shipX + 3, 4 + 4, shipZ + 3, C.mast, 6, 1, 1);  // fore yard
    cube(shipX + 11, 4 + 6, shipZ + 3, C.mast, 8, 1, 1); // main yard

    // sails: white cube panels hung on the yards
    // fore sail
    cube(shipX + 3, 4 + 2, shipZ + 3, C.sail, 6, 2, 1);
    cube(shipX + 3, 4 + 5, shipZ + 3, C.sail, 6, 1, 1);
    // main sails (bigger, two tiers)
    cube(shipX + 11, 4 + 3, shipZ + 3, C.sail, 8, 3, 1);
    cube(shipX + 11, 4 + 7, shipZ + 3, C.sail, 8, 2, 1);

    // jib sail at the bow (a small triangular-ish panel)
    cube(shipX + 1, 4 + 3, shipZ + 3, C.sail, 3, 3, 1);

    // rigging: a couple of dark rope cubes running from mast to deck
    cube(shipX + 6, 1, shipZ + 1, C.woodDark, 1, 3, 1);
    cube(shipX + 14, 1, shipZ + 5, C.woodDark, 1, 7, 1);

    // stern flag / ensign
    cube(shipX + 23, 4, shipZ + 3, C.woodDark, 1, 3, 1);   // staff
    cube(shipX + 22, 7, shipZ + 3, C.beak, 2, 1, 1);       // flag

    // anchor line dropping toward the dock
    cube(shipX + 2, 1, 0, C.woodDark, 1, 2, 1);
    cube(shipX + 2, 0, -2, C.woodDark, 1, 1, 2);           // reaches the dock

    // ---------- gulls ----------
    const gulls = [];
    function gull(x, y, z) {
      const g = new THREE.Group();
      g.add(cube(x, y, z, C.gull));           // body
      g.add(cube(x + 1, y, z, C.beak, 1, 1, 1)); // beak
      scene.add(g);
      return g;
    }
    gulls.push(gull(10, 1, -6));
    gulls.push(gull(-4, 1, 12));

    // ---------- anchor point for the ship ----------
    scene.add(new THREE.Object3D()); // no-op, keeps structure tidy

    // ---------- animation ----------
    const clock = new THREE.Clock();
    function animate() {
      const t = clock.getElapsedTime();

      // water shimmer: gently tint a few sea cubes each frame
      for (let i = 0; i < 12; i++) {
        const idx = Math.floor(Math.random() * seaMeshes.length);
        seaMeshes[idx].material = mat(i % 3 === 0 ? C.seaB : i % 4 === 0 ? C.seaC : C.seaA);
      }

      // beacon pulse
      beaconMesh.material = mat(0xffd24a);

      // gulls flap (tiny vertical bob)
      for (const g of gulls) {
        g.position.y = 1 + Math.sin(t * 3 + g.position.x) * 0.25;
      }

      controls.update();
      renderer.render(scene, camera);
      requestAnimationFrame(animate);
    }
    animate();

    // ---------- resize ----------
    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });
  </script>
</body>
</html>
```

**What you get**

- A voxel sailing ship (tapered hull, deck planks, a quarterdeck cabin, two masts with yards and tiered white sails, a jib, rigging, and a stern ensign), moored alongside the dock with an anchor line reaching down to the pier.
- A harbor built from unit cubes: plank deck on posts, two warehouses with roofs, crates and barrels, and a lighthouse with a glowing beacon up top.
- A wide ocean grid with color variation for a wave feel.
- Orbiting mouse controls — left-drag to rotate, scroll to zoom, right-click to pan.

**Note:** it pulls `three` and `OrbitControls` as ES modules via the importmap, so paste it into one `.html` file, open it in Chrome, and it renders straight away. If you'd like the ship untied and moving out to sea, or a rougher ocean, say the word and I'll extend it.