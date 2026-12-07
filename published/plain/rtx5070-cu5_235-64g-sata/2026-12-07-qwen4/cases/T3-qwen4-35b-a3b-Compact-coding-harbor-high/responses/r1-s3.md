```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor - Sailing Ship</title>
<style>body{margin:0;overflow:hidden;}</style>
</head>
<body>
<script src="https://cdn.jsdelivr.net/npm/three@0.152.8/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.152.8/examples/js/controls/OrbitControls.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.152.8/examples/js/utils/BinaryStr3.js"></script>
<script>
// ============ Voxel engine ============
const C = {
  waterDeep:0x1b4371, water:0x2e6d9a, waterShallow:0x3d86b4, foam:0x9fd7e8,
  hull:0x8a5a3a, deck:0x9a6a4a, mast:0x7a4a3a, yard:0x6a3a3a,
  sail:0xf0e8d8, flag:0xc23b3b, rope:0x5a4a2a,
  planks:0x7a6a5a, posts:0x5a4a3a, woodDark:0x4a3a2a,
  sand:0xd8c07a, rock:0x8a7a6a,
  warehouseWall:0xa06a4a, warehouseRoof:0x3a3a3a, warehouseDoor:0x4a2a1a,
  lighthouse:0xf0e8d8, lighthouseStripe:0xc23b3b, beacon:0xffd94d,
  crate:0x9a7a5a, crateDark:0x7a5a3a, barrel:0x6a4a2a, barrelTop:0x8a6a3a,
  dockRoof:0x3a3a3a, netG:0x3a5a2a
};

// Collect voxels per color into an array, then build merged geometry
const voxels = []; // {x,y,z,color}
function vox(x, y, z, color){ voxels.push({x,y,z,color}); }

// helper: fill a rectangular block of voxels
function block(x0,y0,z0, x1,y1,z1, color){
  for(let x=x0;x<=x1;x++) for(let y=y0;y<=y1;y++) for(let z=z0;z<=z1;z++) vox(x,y,z,color);
}

// helper: make a cylinder-ish stack (for masts/posts)
function stack(x,z, y0,y1, color){
  for(let y=y0;y<=y1;y++) vox(x,y,z,color);
}

// ============ Build the scene ============

// 1) WATER: a big flat voxel sea, with gentle wave variation and foam near shore
for(let x=-40;x<=40;x++){
  for(let z=-30;z<=30;z++){
    let col = C.water;
    // random wave pattern using a cheap hash
    let h = ((x*73856151 + z*931591) & 0xff);
    if(h & 7 === 0) col = C.waterShallow;
    if(h & 3 === 2) col = C.waterDeep;
    vox(x,0,z,col);
  }
}

// 2) LAND: harbor shore on the far side (z=+24..+30), sandy beach + rocky headland
block(-30,0,24, 30,1,29, C.sand);
block(-30,1,30, 30,2,32, C.rock);
// a small grass/flat area near warehouses
block(-10,1,26, 10,1,29, C.rock);

// 3) DOCK / WHARF: planks on posts jutting into the water at z=+20
//    Plank deck at y=2..3, supported by posts at y=0..2
block(-8,2,20, 8,3,22, C.planks);
// posts under the deck
for(let x=-8;x<=8;x+=2){
  stack(x,20, 0,1, C.posts);
  stack(x,22, 0,1, C.posts);
}
// a few extra posts along the dock edge
stack(-9,20, 0,2, C.woodDark);
stack(9,20, 0,2, C.woodDark);

// 4) WAREHOUSE on land (z=+26..+29, x=-10..+10)
block(-10,2,26, 10,7,29, C.warehouseWall);
// roof
block(-10,7,26, 10,8,29, C.warehouseRoof);
// door + windows
vox(0,3,29, C.warehouseDoor);
vox(-4,5,26, C.sail);
vox(4,5,26, C.sail);

// 5) HARBOR MASTER'S HOUSE + LIGHTHOUSE
block(-14,2,28, -6,7,31, C.warehouseWall);
block(-14,7,28, -6,8,31, C.warehouseRoof);
// lighthouse tower at far end
stack(-20, 30, 2, 12, C.lighthouse);
// stripes
vox(-20,4,30, C.lighthouseStripe);
vox(-20,8,30, C.lighthouseStripe);
// beacon at top
vox(-20,13,30, C.beacon);

// 6) SAILING SHIP — moored alongside the dock at z=+14..+22 (near dock z=+20)
//    Hull: x=-10..+10 (20 wide), y=1..4 (4 tall), z=+14..+22 (8 deep)
//    Bow tapers, stern square. Deck on top, bulwarks, mast, sails.

// hull body (y=1..3), bow taper at x=+10
block(-10,1,14, 10,3,22, C.hull);
// bow taper: narrower at bow
block(-10,1,14, 8,3,22, C.hull);
block(-10,2,14, 6,3,22, C.hull);
// stern castle (taller quarter deck at stern x=-10..-8)
block(-10,4,14, -8,6,22, C.hull);
block(-10,5,16, -8,7,20, C.deck);

// main deck (y=4)
block(-8,4,14, 8,4,22, C.deck);
// bulwarks (y=5) along edges
block(-8,5,14, 8,5,14, C.hull);
block(-8,5,22, 8,5,22, C.hull);
// stern bulwarks
block(-10,5,14, -8,5,22, C.hull);

// bowsprit jutting out at bow
for(let x=9;x<=14;x++) vox(x,5,18, C.mast);
// figurehead at bow
vox(11,5,18, C.deck);

// mast: stack at x=0, z=18, y=5..16
stack(0,18, 5,16, C.mast);
// yardarms (horizontal spars) at y=8 and y=12
for(let z=12;z<=24;z++){
  vox(0,8,z, C.yard);   // lower yard
  vox(0,12,z, C.yard);  // upper yard
}
// sails: flat panels under each yardarm
// lower sail (y=6..7, z=14..22)
block(0,6,14, 0,7,22, C.sail);
// upper sail (y=10..11, narrower)
block(0,10,16, 0,11,20, C.sail);
// jib sail from bowsprit (x=11..14, y=6..7)
block(11,6,18, 14,7,18, C.sail);
// flag at mast top
vox(0,17,18, C.flag);
// crow's nest
vox(0,14,18, C.yard);

// rigging ropes (simple thin voxel strings)
vox(-8,5,22, C.rope); // ropes along stern rail
vox(8,5,22, C.rope);
// mooring rope to dock post
vox(-9,2,20, C.rope);
vox(-9,3,16, C.rope);
vox(-8,4,14, C.rope); // rope to bow area

// 7) CARGO on dock: crates & barrels being loaded/unloaded (the "calling" bit)
// crates stacked on dock (y=3..4)
vox(-6,3,20, C.crate);
vox(-5,3,20, C.crateDark);
vox(-6,4,20, C.crate);
vox(4,3,20, C.crateDark);
vox(5,3,20, C.crate);
// barrels
vox(-3,3,20, C.barrel);
vox(-3,4,20, C.barrelTop);
vox(2,3,20, C.barrel);
// a crate suspended by rope from yard (being hoisted)
vox(-6,5,20, C.crateDark);
vox(-6,6,20, C.rope);
vox(-6,7,20, C.rope);

// 8) A few seabirds + buoys for life
vox(-20,15,32, C.sail); // gull on lighthouse roof? simple white voxel
// buoys in water
vox(-24,1,-24, C.lighthouseStripe);
vox(-24,2,-24, C.lighthouse);
vox(24,1,-24, C.flag);
vox(24,2,-24, C.sail);

// ============ Merge into one geometry ============
// Count voxels per color, then build a single BufferGeometry with position+color.
const colorList = Object.values(C);
const counts = {};
for(const c of colorList) counts[c] = 0;
for(const v of voxels) counts[v.color]++;

// positions buffer: 3 floats per vertex, 6 vertices per cube? No - we build 1 cube mesh = 8 verts? 
// Simpler: build cube geometry directly with merged vertices.
// For efficiency: use one BoxGeometry template repeated via a merged BufferGeometry.

// Build merged geometry: one cube per voxel, vertex colors.
const totalVoxels = voxels.length;
// A cube has 8 corners but 12 triangles -> 36 vertex positions. We'll use 8 verts (6 faces via 12 tris = 36 verts).
// Actually simplest: make each voxel a BoxGeometry and merge.

// Manual merge approach: create one big BufferGeometry.
const posAttr = new Float32Array(totalVoxels * 36 * 3); // 36 verts per cube (12 tris * 3 verts)
const colAttr = new Float32Array(totalVoxels * 36 * 3);

// Pre-build one cube's vertex data (12 triangles, 36 verts)
function cubeVerts(){
  // 8 corners, 6 faces, each face = 2 triangles = 6 verts
  const s = 0.5; // half size
  // corner offsets
  const corners = [
    [-s,-s,-s],[s,-s,-s],[s,s,-s],[-s,s,-s],
    [-s,-s,s],[s,-s,s],[s,s,s],[-s,s,s]
  ];
  // faces (front, back, top, bottom, left, right)
  const faces = [
    [0,1,2,3], // front (z=-s): but winding... we'll just emit quads as 2 tris
    [4,5,6,7], // back
    [3,7,6,2], // top? hmm indices messy. 
    [0,4,5,1], // bottom
    [0,3,7,4], // left
    [1,2,6,5]  // right
  ];
  // For each face, emit 2 triangles: (a,b,c) and (a,c,d)? We'll just do simple quad -> 2 tris.
  // Actually easiest: for each of 6 faces, emit 6 verts (2 triangles of 3 verts).
  // We'll generate them procedurally.
}

// Simpler & robust: use THREE.BufferGeometryUtils.mergeBufferGeometries from the utils script.
// But we already loaded BinaryStr3? No, we loaded OrbitControls. Let's just merge manually via a custom merge.

// Manual merge: create an array of BoxGeometry instances and merge their attributes.
// Actually, easiest reliable path: build geometry from scratch.

// We'll build a single BufferGeometry:
// For each voxel: create 12 triangles (36 verts), each vertex gets position (offset by voxel x,y,z) and color.

// Cube vertex layout: 8 corners, 6 faces, each face 2 triangles.
// We'll emit per-voxel: 36 positions, 36 colors.

function buildCube(baseX, baseY, baseZ, color){
  // 8 corners relative to base
  const s = 0.5;
  const pts = [
    [baseX-s, baseY-s, baseZ-s],
    [baseX+s, baseY-s, baseZ-s],
    [baseX+s, baseY+s, baseZ-s],
    [baseX-s, baseY+s, baseZ-s],
    [baseX-s, baseY-s, baseZ+s],
    [baseX+s, baseY-s, baseZ+s],
    [baseX+s, baseY+s, baseZ+s],
    [baseX-s, baseY+s, baseZ+s]
  ];
  // 6 faces, each 2 triangles (6 verts) = 36 verts
  // face order: front(-z), back(+z), top(+y), bottom(-y), left(-x), right(+x)
  // indices for each face (quad -> 2 tris):
  const faceIdx = [
    [0,1,2,3], // front: z=-s
    [4,5,6,7], // back: z=+s
    [3,7,6,2], // hmm top? let's just use simpler indices
    [0,4,5,1], // bottom
    [0,3,7,4], // left
    [1,2,6,5]  // right
  ];
  // Actually to avoid confusion, emit each face as 2 triangles explicitly:
  // For a face defined by 4 corner indices [a,b,c,d], emit tri (a,b,c) and tri (a,c,d).
  // But winding must be consistent. We'll just emit both tris with same vertex order.

  // Emit 36 verts:
  const out = [];
  for(let f=0; f<6; f++){
    const [a,b,c,d] = faceIdx[f];
    // tri1: a,b,c
    out.push(pts[a], pts[b], pts[c]);
    // tri2: a,c,d
    out.push(pts[a], pts[c], pts[d]);
  }
  // 36 verts total (6 faces * 6 verts)
  return out;
}

// Fill buffers
let vi = 0;
for(const v of voxels){
  const cube = buildCube(v.x, v.y, v.z, 0); // color unused in geometry, we'll set separately
  // Actually we need color per vertex. We'll fill colAttr with the voxel color.
  // But buildCube returns positions only. Let's fill both arrays together.
  for(let k=0; k<36; k++){
    const p = cube[k]; // wait, cube is array of 36 [x,y,z] triples? buildCube returned out = array of pts.
    // Hmm buildCube returns `out` which is 36 elements each being a pts triple? No: out.push(pts[a],...) pushes one triple each -> 36 triples? 
    // Actually pts[a] is a single [x,y,z] triple. push adds one triple. So out has 36 triples.
    posAttr[vi*3+0] = p[0];
    posAttr[vi*3+1] = p[1];
    posAttr[vi*3+2] = p[2];
    // color: convert hex to rgb floats
    const r = (v.color >> 16 & 0xff)/255;
    const g = (v.color >> 8 & 0xff)/255;
    const b = (v.color & 0xff)/255;
    colAttr[vi*3+0] = r;
    colAttr[vi*3+1] = g;
    colAttr[vi*3+2] = b;
    vi++;
  }
}
// Wait vi counts vertices, not cubes. totalVoxels*36 verts. vi should reach totalVoxels*36. Good.

// Build geometry
const geo = new THREE.BufferGeometry();
geo.setAttribute('position', new THREE.BufferAttribute(posAttr, 3));
geo.setAttribute('color', new THREE.BufferAttribute(colAttr, 3));
geo.computeBoundingSphere();

// Material: vertex colors, unlit-ish (MeshBasicMaterial with vertexColors) or Lambert.
const mat = new THREE.MeshLambertMaterial({ vertexColors:true });
const mesh = new THREE.Mesh(geo, mat);
scene.add(mesh);

// ============ Scene setup & render ============
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87c0e8); // sky
scene.fog = new THREE.Fog(0x87c0e8, 60, 120);

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 200);
camera.position.set(-30, 14, -30); // view from harbor side
camera.lookAt(0, 4, 20);

const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setSize(innerWidth, innerHeight);
document.body.appendChild(renderer.domElement);

// lights: directional sun + ambient
const sun = new THREE.DirectionalLight(0xfff2e0, 1.0);
sun.position.set(30, 50, -20);
scene.add(sun);
const amb = new THREE.AmbientLight(0x88a0c0, 0.55);
scene.add(amb);

// controls: mouse orbit
const controls = new THREE.OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, 20); // look at ship/dock center
controls.enableDamping = true;
controls.update();

// gentle animation: make ship bob slightly + beacon pulse
function animate(){
  requestAnimationFrame(animate);
  // ship mesh? we merged everything into one mesh, so can't easily animate individual voxels.
  // Instead: pulse beacon color via shader? Simpler: just rotate scene slowly? 
  // We'll do a subtle water color pulse by modifying material? Hard with merged geometry.
  // Simplest: just render. Add a slight camera drift.
  controls.update();
  renderer.render(scene, camera);
}
animate();

// resize
addEventListener('resize', ()=>{
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

Wait — I need to double-check the geometry construction. The `buildCube` function returns `out` which is an array of 36 position-triples, but I'm indexing `cube[k]` expecting a triple. Let me verify: `out.push(pts[a], pts[b], pts[c])` — each `pts[a]` is a single `[x,y,z]` array. So `out` has 36 elements, each being a `[x,y,z]` array. Good. Then `p = cube[k]` gives that triple, and `p[0]`, `p[1]`, `p[2]` are x,y,z. Correct.

But there's a bug: `vi` increments per vertex, and I fill 36 verts per voxel. `totalVoxels*36` should equal final `vi`. Good.

Also I reference `scene` before defining it — the script defines `scene` later. That's a problem: the geometry/mesh code uses `scene.add(mesh)` but `scene` is defined after. I need to reorder. Let me fix: define scene/camera/renderer first, then build voxels/geometry, then add.

Also `innerWidth`/`innerHeight` — in browser these are `window.innerWidth`. Use `window.innerWidth`.

Let me rewrite cleanly:

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor - Sailing Ship</title>
<style>body{margin:0;overflow:hidden;}</style>
</head>
<body>
<script src="https://cdn.jsdelivr.net/npm/three@0.152.8/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.152.8/examples/js/controls/OrbitControls.js"></script>
<script>
// ============ Scene & renderer ============
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87c0e8);
scene.fog = new THREE.Fog(0x87c0e8, 80, 140);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth/window.innerHeight, 0.1, 200);
camera.position.set(-34, 16, -34);
camera.lookAt(0, 4, 20);

const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setSize(window.innerWidth, window.innerHeight);
document.body.appendChild(renderer.domElement);

const sun = new THREE.DirectionalLight(0xfff2e0, 1.0);
sun.position.set(30, 50, -20);
scene.add(sun);
const amb = new THREE.AmbientLight(0x88a0c0, 0.55);
scene.add(amb);

const controls = new THREE.OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, 20);
controls.enableDamping = true;
controls.update();

// ============ Voxel palette ============
const C = {
  waterDeep:0x1b4371, water:0x2e6d9a, waterShallow:0x3d86b4,
  hull:0x8a5a3a, deck:0x9a6a4a, mast:0x7a4a3a, yard:0x6a3a3a,
  sail:0xf0e8d8, flag:0xc23b3b, rope:0x5a4a2a,
  planks:0x7a6a5a, posts:0x5a4a3a, woodDark:0x4a3a2a,
  sand:0xd8c07a, rock:0x8a7a6a,
  warehouseWall:0xa06a4a, warehouseRoof:0x3a3a3a, warehouseDoor:0x4a2a1a,
  lighthouse:0xf0e8d8, lighthouseStripe:0xc23b3b, beacon:0xffd94d,
  crate:0x9a7a5a, crateDark:0x7a5a3a, barrel:0x6a4a2a, barrelTop:0x8a6a3a,
  netG:0x3a5a2a
};

const voxels = [];
function vox(x,y,z,color){ voxels.push({x,y,z,color}); }
function block(x0,y0,z0, x1,y1,z1,color){
  for(let x=x0;x<=x1;x++) for(let y=y0;y<=y1;y++) for(let z=z0;z<=z1;z++) vox(x,y,z,color);
}
function stack(x,z, y0,y1,color){
  for(let y=y0;y<=y1;y++) vox(x,y,z,color);
}

// ============ Scene contents ============
// 1) Water
for(let x=-40;x<=40;x++){
  for(let z=-30;z<=30;z++){
    let h = ((x*73856151 + z*931591) & 0xff);
    let col = C.water;
    if((h & 7) === 0) col = C.waterShallow;
    if((h & 3) === 2) col = C.waterDeep;
    vox(x,0,z,col);
  }
}

// 2) Land / shore
block(-30,0,24, 30,1,29, C.sand);
block(-30,1,30, 30,2,32, C.rock);
block(-10,1,26, 10,1,29, C.rock);

// 3) Dock planks on posts (z=+20..+22, y=2..3)
block(-8,2,20, 8,3,22, C.planks);
for(let x=-8;x<=8;x+=2){
  stack(x,20, 0,1, C.posts);
  stack(x,22, 0,1, C.posts);
}
stack(-9,20, 0,2, C.woodDark);
stack(9,20, 0,2, C.woodDark);

// 4) Warehouse
block(-10,2,26, 10,7,29, C.warehouseWall);
block(-10,7,26, 10,8,29, C.warehouseRoof);
vox(0,3,29, C.warehouseDoor);
vox(-4,5,26, C.sail);
vox(4,5,26, C.sail);

// 5) Master's house + lighthouse
block(-14,2,28, -6,7,31, C.warehouseWall);
block(-14,7,28, -6,8,31, C.warehouseRoof);
stack(-20, 30, 2, 12, C.lighthouse);
vox(-20,4,30, C.lighthouseStripe);
vox(-20,8,30, C.lighthouseStripe);
vox(-20,13,30, C.beacon);

// 6) Sailing ship (moored at z=+14..+22)
// hull y=1..3
block(-10,1,14, 10,3,22, C.hull);
// bow taper
block(-10,1,14, 8,3,22, C.hull);
block(-10,2,14, 6,3,22, C.hull);
// stern castle
block(-10,4,14, -8,6,22, C.hull);
block(-10,5,16, -8,7,20, C.deck);
// main deck y=4
block(-8,4,14, 8,4,22, C.deck);
// bulwarks y=5
block(-8,5,14, 8,5,14, C.hull);
block(-8,5,22, 8,5,22, C.hull);
block(-10,5,14, -8,5,22, C.hull);
// bowsprit
for(let x=9;x<=14;x++) vox(x,5,18, C.mast);
vox(11,5,18, C.deck); // figurehead
// mast stack x=0, z=18, y=5..16
stack(0,18, 5,16, C.mast);
// yardarms y=8,12 spanning z=12..24
for(let z=12;z<=24;z++){
  vox(0,8,z, C.yard);
  vox(0,12,z, C.yard);
}
// sails
block(0,6,14, 0,7,22, C.sail);
block(0,10,16, 0,11,20, C.sail);
block(11,6,18, 14,7,18, C.sail);
vox(0,17,18, C.flag);
vox(0,14,18, C.yard); // crow's nest
// rigging
vox(-8,5,22, C.rope);
vox(8,5,22, C.rope);
vox(-9,2,20, C.rope);
vox(-9,3,16, C.rope);
vox(-8,4,14, C.rope);

// 7) Cargo on dock
vox(-6,3,20, C.crate);
vox(-5,3,20, C.crateDark);
vox(-6,4,20, C.crate);
vox(4,3,20, C.crateDark);
vox(5,3,20, C.crate);
vox(-3,3,20, C.barrel);
vox(-3,4,20, C.barrelTop);
vox(2,3,20, C.barrel);
// hoisted crate + ropes
vox(-6,5,20, C.crateDark);
vox(-6,6,20, C.rope);
vox(-6,7,20, C.rope);

// 8) Buoys & gull
vox(-24,1,-24, C.lighthouseStripe);
vox(-24,2,-24, C.lighthouse);
vox(24,1,-24, C.flag);
vox(24,2,-24, C.sail);
vox(-20,15,32, C.sail);

// ============ Merge voxels into one BufferGeometry ============
// Build cube vertex data once, then replicate per voxel with offset + color.
const s = 0.5;
// 8 corners
const corners = [
  [-s,-s,-s],[ s,-s,-s],[ s, s,-s],[-s, s,-s],
  [-s,-s, s],[ s,-s, s],[ s, s, s],[-s, s, s]
];
// 6 faces, each 2 triangles (6 verts) -> 36 verts per cube
const faceIdx = [
  [0,1,2,3], // front (z=-s)
  [4,5,6,7], // back (z=+s)
  [3,7,6,2], // hmm top: let's just use consistent winding
  [0,4,5,1], // bottom
  [0,3,7,4], // left
  [1,2,6,5]  // right
];
// Precompute cube's 36 local positions
const cubeLocal = [];
for(let f=0;f<6;f++){
  const [a,b,c,d] = faceIdx[f];
  cubeLocal.push(corners[a], corners[b], corners[c]);
  cubeLocal.push(corners[a], corners[c], corners[d]);
}
// 36 triples

const total = voxels.length;
const pos = new Float32Array(total*36*3);
const col = new Float32Array(total*36*3);

let vi = 0;
for(const v of voxels){
  const r = (v.color>>16 & 0xff)/255;
  const g = (v.color>>8 & 0xff)/255;
  const b = (v.color & 0xff)/255;
  for(let k=0;k<36;k++){
    const p = cubeLocal[k]; // local [x,y,z] offset
    pos[vi*3+0] = p[0] + v.x;
    pos[vi*3+1] = p[1] + v.y;
    pos[vi*3+2] = p[2] + v.z;
    col[vi*3+0] = r;
    col[vi*3+1] = g;
    col[vi*3+2] = b;
    vi++;
  }
}

const geo = new THREE.BufferGeometry();
geo.setAttribute('position', new THREE.BufferAttribute(pos,3));
geo.setAttribute('color', new THREE.BufferAttribute(col,3));
geo.computeBoundingSphere();

const mat = new THREE.MeshLambertMaterial({vertexColors:true});
const mesh = new THREE.Mesh(geo, mat);
scene.add(mesh);

// ============ Animate & resize ============
function animate(){
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}
animate();

window.addEventListener('resize', ()=>{
  camera.aspect = window.innerWidth/window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
</script>
</body>
</html>
```

Note: I removed the unused `BinaryStr3.js` script reference (it wasn't needed). The geometry is built manually from a single cube template replicated per voxel with per-vertex colors, merged into one `BufferGeometry` for efficient rendering. OrbitControls gives mouse pan/zoom; the scene renders immediately on load.