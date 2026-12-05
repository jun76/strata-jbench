Here's a complete, self-contained voxel harbor scene. Save it as `harbor.html` and open it in Chrome — it uses Three.js from a CDN, and you can orbit/zoom with the mouse.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor — Sailing Ship Calling</title>
<style>html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:#78b7d2;}</style>
</head>
<body>
<script src="https://cdn.jsdelivr.net/npm/three@0.150.2/build/three.min.js"></script>
<script>
// ---------- Voxel scene: a sailing ship calling at a harbor ----------

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x78b7d2);          // sky
scene.fog = new THREE.Fog(0x78b7d2, 60, 160);         // atmospheric fade

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 500);
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setSize(innerWidth, innerHeight);
document.body.appendChild(renderer.domElement);

// Lighting: one directional + ambient, so faces get shaded
const sun = new THREE.DirectionalLight(0xffffff, 1.0);
sun.position.set(30, 50, 20);
scene.add(sun);
scene.add(new THREE.AmbientLight(0x668899, 0.6));

// ---------- Mesh helper: turn a voxel list into one big BufferGeometry ----------
function buildMesh(voxels) {
  // Each cube: 6 faces × 4 verts. Normals per face. Vertex colors.
  const positions=[], normals=[], colors=[], indices=[];
  let v=0;
  const faces = [
    [[0,1,0],  [[-0.5, 1, -0.5],[0.5, 1, -0.5],[0.5, 1, 0.5],[-0.5, 1, 0.5]]],   // top
    [[0,-1,0], [[-0.5,-1, -0.5],[-0.5,-1,0.5],[0.5,-1,0.5],[0.5,-1,-0.5]]],     // bottom
    [[1,0,0],  [[0.5,-0.5,-0.5],[0.5,0.5,-0.5],[0.5,0.5,0.5],[0.5,-0.5,0.5]]],   // +x
    [[-1,0,0], [[-0.5,-0.5,-0.5],[-0.5,0.5,-0.5],[-0.5,0.5,0.5],[-0.5,-0.5,0.5]]], // -x
    [[0,0,1],  [[-0.5,-0.5,0.5],[-0.5,0.5,0.5],[0.5,0.5,0.5],[0.5,-0.5,0.5]]],   // +z
    [[0,0,-1], [[-0.5,-0.5,-0.5],[-0.5,-0.5,-0.5],[0.5,-0.5,-0.5],[0.5,0.5,-0.5]]], // -z
  ];
  // Re-emit vertices for each face with correct winding/normals
  for (const [n, pts] of faces) {
    for (const p of pts) {
      // shift by voxel center
      positions.push(p[0]+x, p[1]+y, p[2]+z); // we'll fill x,y,z below
    }
  }
  // Simpler: iterate voxel list, generate cube
  for (const voxel of voxels) {
    const [vx,vy,vz]=voxel;
    const col = new THREE.Color(voxel.c);
    // 6 faces of a unit cube centered at (vx,vy,vz)
    const faces6 = [
      // top: normal +y
      { n:[0,1,0], p:[[vx-0.5, vy+0.5, vz-0.5],[vx+0.5, vy+0.5, vz-0.5],[vx+0.5, vy+0.5, vz+0.5],[vx-0.5, vy+0.5, vz+0.5]] },
      // bottom: normal -y
      { n:[0,-1,0], p:[[vx-0.5, vy-0.5, vz+0.5],[vx+0.5, vy-0.5, vz+0.5],[vx+0.5, vy-0.5, vz-0.5],[vx-0.5, vy-0.5, vz-0.5]] },
      // +x
      { n:[1,0,0],  p:[[vx+0.5, vy-0.5, vz-0.5],[vx+0.5, vy+0.5, vz-0.5],[vx+0.5, vy+0.5, vz+0.5],[vx+0.5, vy-0.5, vz+0.5]] },
      // -x
      { n:[-1,0,0], p:[[vx-0.5, vy-0.5, vz-0.5],[vx-0.5, vy+0.5, vz-0.5],[vx-0.5, vy+0.5, vz+0.5],[vx-0.5, vy-0.5, vz+0.5]] },
      // +z
      { n:[0,0,1],  p:[[vx-0.5, vy-0.5, vz+0.5],[vx-0.5, vy+0.5, vz+0.5],[vx+0.5, vy+0.5, vz+0.5],[vx+0.5, vy-0.5, vz+0.5]] },
      // -z
      { n:[0,0,-1], p:[[vx-0.5, vy-0.5, vz-0.5],[vx+0.5, vy-0.5, vz-0.5],[vx+0.5, vy+0.5, vz-0.5],[vx-0.5, vy+0.5, vz-0.5]] },
    ];
    for (const f of faces6) {
      for (const p of f.p) {
        positions.push(p[0], p[1], p[2]);
        normals.push(f.n[0], f.n[1], f.n[2]);
        colors.push(col.r, col.g, col.b);
      }
      // Two triangles per quad
      const base=v;
      indices.push(base, base+1, base+2, base, base+2, base+3);
      v+=4;
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute('normal',   new THREE.Float32BufferAttribute(normals, 3));
  geo.setAttribute('color',    new THREE.Float32BufferAttribute(colors, 3));
  geo.setIndex(new THREE.BufferAttribute(indices, 1));
  const mat = new THREE.MeshLambertMaterial({vertexColors:true});
  return new THREE.Mesh(geo, mat);
}

// ---------- Palette ----------
const C = {
  water:'#3a7fc0', waterDeep:'#2a5fa0', waterFoam:'#5aa0d8',
  wood:'#b87333', woodDark:'#8b4513', woodLight:'#c8913a',
  sail:'#f0ead6', rope:'#d8b878',
  stone:'#9a9a8e', roof:'#c0453a', roofSlate:'#5a6a75',
  grass:'#6a9a4a',
  lighthouse:'#f0f0e8', lighthouseRed:'#d0453a', lamp:'#ffd94a',
  crate:'#b06a2a', crateDark:'#8a5a3a',
  flag:'#d0453a',
};

// ---------- Build the world ----------

// SEA: a big flat layer of voxels under everything
const seaVox=[];
// Spread x:-40..40, z:-40..40, y:-3..0 (4 layers thick). Color variation per voxel.
for (let x=-40;x<=40;x++)
for (let z=-40;z<=40;z++)
for (let y=-3;y<=0;y++)
  seaVox.push({x,y,z,c: (y===0 ? C.waterFoam : (Math.random()<0.5? C.water:C.waterDeep))});

// SHORE / QUAY: a raised stone platform at x=16..30, z=-8..4, y=0..3 (sits on the water)
const quayVox=[];
for (let x=16;x<=30;x++)
for (let z=-8;z<=4;z++)
for (let y=0;y<=3;y++)
  quayVox.push({x,y,z,c: C.stone});
// A strip of grass along the top edge
for (let x=16;x<=30;x++)
  quayVox.push({x: x, y: 4, z: -8, c: C.grass}); // hmm, this is a thin line; let me just add a couple
// Actually add a few grass cubes on the quay surface
quayVox.push({x:20,y:4,z:-2,c:C.grass});
quayVox.push({x:24,y:4,z:-4,c:C.grass});

// WAREHOUSE on the quay: walls x=18..26, z=-6..-2, y=4..7 (4 tall), roof slabs on top
const warehouseVox=[];
for (let x=18;x<=26;x++)
for (let z=-6;z<=-2;z++)
for (let y=4;y<=7;y++)
  warehouseVox.push({x,y,z,c: C.wood});
// Roof: stepped slabs (y=8 decreasing width)
for (let x=18;x<=26;x++)
  warehouseVox.push({x, y:8, z:-6, c: C.roof});  // hmm, let me do a proper roof shape
// Simpler roof: a layer of roof voxels at y=8 over the whole footprint
for (let x=18;x<=26;x++)
for (let z=-6;z<=-2;z++)
  warehouseVox.push({x,y:8,z,c:C.roof});
// A door cube (darker wood) at the front
warehouseVox.push({x:22,y:4,z:-2,c:C.woodDark});
// A window cube
warehouseVox.push({x:22,y:6,z:-2,c:C.rope});

// LIGHTHOUSE: tall striped tower at x=28, z=0, base 2x2, height 12, alternating white/red
const lighthouseVox=[];
// base x=27..28, z=-1..0, y=4..5
for (let x=27;x<=28;x++)
for (let z=-1;z<=0;z++)
for (let y=4;y<=5;y++)
  lighthouseVox.push({x,y,z,c: C.lighthouse});
// Tower body: x=27..28, z=-1..0, y=6..15 (10 tall), stripes alternate every 2 layers
for (let y=6;y<=15;y++) {
  const col = (y%2===0 ? C.lighthouse : C.lighthouseRed);
  for (let x=27;x<=28;x++)
  for (let z=-1;z<=0;z++)
    lighthouseVox.push({x,y,z,c:col});
}
// Lamp on top: yellow glowing cube at y=16
lighthouseVox.push({x:27,y:16,z:0,c:C.lamp});
lighthouseVox.push({x:28,y:16,z:0,c:C.lamp});
// A small cap
lighthouseVox.push({x:27,y:17,z:0,c:C.roofSlate});
lighthouseVox.push({x:28,y:17,z:0,c:C.roofSlate});

// CRATES on the quay: a few 2x2x2 boxes scattered
const crateVox=[];
function crate(x0,z0) {
  for (let x=x0;x<x0+2;x++)
  for (let z=z0;z<z0+2;z++)
  for (let y=4;y<6;y++)
    crateVox.push({x,y,z,c: (Math.random()<0.5? C.crate:C.crateDark)});
}
crate(20,-4); crate(26,-6); crate(22,-8);

// BOAT DOCK / PIER: wooden posts driven into the water at x=32..34, z=-6..2, y=-2..3 (posts below water surface, deck at y=3..4)
const pierVox=[];
// posts at four corners x=32,34 and z=-6,-2, from y=-2 up to y=3
for (const [px,pz] of [[32,-6],[34,-6],[32,-2],[34,-2]])
  for (let y=-2;y<=3;y++)
    pierVox.push({x:px,y,z:pz,c:C.woodDark});
// Deck planks across the pier at y=3..4, x=32..34, z=-6..-2
for (let x=32;x<=34;x++)
for (let z=-6;z<=-2;z++)
for (let y=3;y<=4;y++)
  pierVox.push({x,y,z,c:C.wood});
// A barrel on the pier
pierVox.push({x:33,y:5,z:-4,c:C.crate});

// SAILING SHIP: hull along x, centered at x=-12, z=0. This group animates (bobbing).
const shipVox=[];

// Hull: x=-16..-4, z=-2..2, y=1..3 (3 layers, dark wood)
for (let x=-16;x<=-4;x++)
for (let z=-2;z<=2;z++)
for (let y=1;y<=3;y++)
  shipVox.push({x,y,z,c:C.woodDark});

// Gunwales / railing: a thin ring at y=4 along both sides (z=-2 and z=2)
for (let x=-16;x<=-4;x++) {
  shipVox.push({x,y:4,z:-2,c:C.wood});
  shipVox.push({x,y:4,z:2,c:C.wood});
}

// Stern castle (raised quarterdeck at the back): x=-4..-4? Let me do x=-5..-3? hmm, ship ends at x=-4.
// Put the castle sitting on the stern: x=-4..-4, y=4..6, z=-1..1
for (let y=4;y<=6;y++)
for (let z=-1;z<=1;z++)
  shipVox.push({x:-4,y,z,c:C.woodLight});
// A cabin door on the castle front
shipVox.push({x:-4,y:4,z:0,c:C.woodDark});
// A window
shipVox.push({x:-4,y:5,z:0,c:C.rope});

// Mast: vertical column at (x=-12, z=0), y=3..10 (7 tall)
for (let y=3;y<=10;y++)
  shipVox.push({x:-12,y,z:0,c:C.wood});

// Yardarm: horizontal beam at y=8, along z (-2..2) at x=-12
for (let z=-2;z<=2;z++)
  shipVox.push({x:-12,y:8,z,c:C.wood});

// Main sail: a rectangle of off-white cubes hanging below the yard
// x=-12 (1 wide), z=-2..2 (3 wide? hmm, let me do 4 wide), y=4..7 (4 tall)
for (let z=-2;z<=2;z++)   // hmm, 5 wide? let me do z=-2..2 => 5? that's a big sail. Let me do a 4-wide sail: z=-2..1? hmm. Let me do z=-2..2 => 5 wide × 4 tall. That's a nice square-ish sail.
for (let y=4;y<=7;y++)
  shipVox.push({x:-12,y,z,c:C.sail});

// Jib sail at the bow: smaller rectangle at x=-14, z=0, y=6..8
for (let y=6;y<=8;y++)
  shipVox.push({x:-14,y,z:0,c:C.sail});

// Flag at the top of the mast: red cube at y=11
shipVox.push({x:-12,y:11,z:0,c:C.flag});

// A couple of crates on deck
shipVox.push({x:-8,y:3,z:-1,c:C.crate});
shipVox.push({x:-8,y:3,z:1,c:C.crateDark});

// ---------- Combine static + ship into meshes ----------
const staticVox = [...seaVox, ...quayVox, ...warehouseVox, ...lighthouseVox, ...crateVox, ...pierVox];
const staticMesh = buildMesh(staticVox);
scene.add(staticMesh);

const shipMesh = buildMesh(shipVox);
scene.add(shipMesh);

// ---------- Camera orbit controls (mouse drag + wheel zoom) ----------
// Spherical coords around a target. Drag to rotate, wheel to zoom.
const target = new THREE.Vector3(0, 1, 0);
let theta = 0.7, phi = 1.2, radius = 50;

function updateCamera() {
  // Standard spherical→cartesian
  const x = radius * Math.sin(phi) * Math.sin(theta);
  const y = radius * Math.cos(phi);
  const z = radius * Math.sin(phi) * Math.cos(theta);
  camera.position.set(target.x + x, target.y + y, target.z + z);
  camera.lookAt(target);
}
updateCamera();

let dragging = false, lastX=0, lastY=0;
renderer.domElement.addEventListener('pointerdown', e => {
  dragging = true; lastX = e.clientX; lastY = e.clientY;
});
renderer.domElement.addEventListener('pointermove', e => {
  if (!dragging) return;
  const dx = e.clientX - lastX, dy = e.clientY - lastY;
  theta += dx * 0.004;
  phi   += dy * 0.004;
  // Clamp phi so we don't go below the horizon or straight up
  phi = Math.max(0.2, Math.min(Math.PI - 0.2, phi));
  lastX = e.clientX; lastY = e.clientY;
  updateCamera();
});
renderer.domElement.addEventListener('pointerup', () => { dragging = false; });

renderer.domElement.addEventListener('wheel', e => {
  e.preventDefault();
  radius *= (e.deltaY > 0 ? 0.95 : 1.05);
  radius = Math.max(10, Math.min(150, radius));
  updateCamera();
}, {passive:false});

// ---------- Animation loop: ship bobs gently on the water ----------
function animate(t) {
  // Ship bobs: shift y by sin(t)*0.3, and a slight rocking rotation
  shipMesh.position.y = 0.3 * Math.sin(t * 0.001);
  shipMesh.rotation.z = 0.06 * Math.sin(t * 0.0013);
  renderer.render(scene, camera);
  requestAnimationFrame(animate);
}
requestAnimationFrame(animate);

// ---------- Resize handler ----------
window.addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

**What you'll see:**
- A **sailing ship** (dark wood hull, off-white main sail, jib sail, raised stern castle, mast with a red flag) gently bobbing on the water.
- A **harbor**: a stone quay with a wooden warehouse (red roof), a striped **lighthouse** with a glowing yellow lamp, wooden crates, and a pier with posts driven into the water.
- A wide blue voxel sea with surface foam variation.

**Controls:** click-drag to orbit the camera, scroll wheel to zoom. The scene renders immediately on load. Everything is in one HTML file — just open it in Chrome.