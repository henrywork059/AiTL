import type { MapPose } from "../../lib/MapViewContext";
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { makeSignalVisual, type SignalVisual } from "../signalMeshes";
import { customGeometry, DEFAULT_JUNCTION_GEOMETRY, mapPosition, mapStructureKey, overlayMarker, phaseAspects, mapDetailLevel, type MapLink, type MapOverlay, type NetworkMapNode } from "../../lib/networkMapModel";
import { NetworkSimulationVisuals, type MapSimulation } from "./NetworkSimulationVisuals";

type NodeVisual = { bounds: THREE.Sphere; group: THREE.Group; detail: THREE.Group; signals: THREE.Group; marker: THREE.Mesh; ring: THREE.Mesh; vehicleVisual:SignalVisual; pedestrianVisual:SignalVisual };
type Move = { target: THREE.Vector3; position: THREE.Vector3 };

/** One renderer and one set of controls for the entire schematic. */
export class NetworkMapRenderer {
  private scene = new THREE.Scene();
  private camera = new THREE.PerspectiveCamera(45, 1, .1, 1200);
  private renderer: THREE.WebGLRenderer;
  private controls: OrbitControls;
  private root = new THREE.Group();
  private simulation = new NetworkSimulationVisuals();
  private cube = new THREE.BoxGeometry(1, 1, 1);
  private disc = new THREE.CylinderGeometry(1, 1, 1, 28);
  private ringGeometry = new THREE.RingGeometry(1, 1.08, 48);
  private materials: Record<string, THREE.MeshStandardMaterial> = {};
  private visuals = new Map<string, NodeVisual>();
  private generated: THREE.BufferGeometry[] = [];
  private vehicleSignal = makeSignalVisual("vehicle");
  private pedestrianSignal = makeSignalVisual("pedestrian");
  private grid = new THREE.GridHelper(300, 60, 0x47504b, 0x303733);
  private ground: THREE.Mesh;
  private observer: ResizeObserver;
  private frame: number | null = null;
  private flashTimer:number|null=null;
  private disposed = false;
  private suspended=false;
  private structure = "";
  private poseRestored=false;
  private nodes: NetworkMapNode[] = [];
  private selected: string | null = null;
  private linksVisible = true;
  private overlay: MapOverlay = "overview";
  private linked = new Set<string>();
  private move: Move | null = null;
  private pointer: { x: number; y: number } | null = null;
  private raycaster = new THREE.Raycaster();
  private frustum=new THREE.Frustum();
  private projection=new THREE.Matrix4();
  private detailLevel: "far"|"middle"|"near"|null = null;
  private reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  private deviceAsset: THREE.Group | null = null;
  private deviceStatus: "loading" | "loaded" | "unavailable" = "loading";

  private disposeDeviceAsset(asset: THREE.Group) {
    const geometries = new Set<THREE.BufferGeometry>(), materials = new Set<THREE.Material>();
    asset.traverse(object => {
      const mesh = object as THREE.Mesh;
      if (!mesh.isMesh) return;
      geometries.add(mesh.geometry);
      (Array.isArray(mesh.material) ? mesh.material : [mesh.material]).forEach(material => materials.add(material));
    });
    geometries.forEach(geometry => geometry.dispose());
    materials.forEach(material => material.dispose());
  }

  private populateDevice(body: THREE.Group) {
    body.clear();
    if (this.deviceAsset) body.add(this.deviceAsset.clone(true));
    else {
      this.box(body,0,0,0,.32,.24,.17,"device");
      this.box(body,0,-.09,.09,.246,.014,.005,"accent");
    }
  }

  constructor(private host: HTMLDivElement, private labelFor: (id: string) => HTMLButtonElement | undefined,
    private select: (id: string) => void, private detailChanged: (detail:"far"|"middle"|"near")=>void = ()=>{},
    private deviceChanged: (status:"loading"|"loaded"|"unavailable")=>void = ()=>{}) {
    this.renderer = new THREE.WebGLRenderer({ antialias: true });
    // The concept is visual only. One loaded asset is shared by all mounts;
    // the schematic fallback remains available if loading fails.
    new GLTFLoader().load(`${import.meta.env.BASE_URL}models/MD-01.glb`, gltf => {
      if (this.disposed) { this.disposeDeviceAsset(gltf.scene); return; }
      this.deviceAsset = gltf.scene;
      this.deviceStatus = "loaded"; if (!this.suspended) this.deviceChanged(this.deviceStatus);
      this.root.traverse(object => {
        if (object.name === "mesh-device-body" && object instanceof THREE.Group) this.populateDevice(object);
      });
      this.schedule();
    }, undefined, () => { if (!this.disposed) { this.deviceStatus = "unavailable"; if (!this.suspended) this.deviceChanged(this.deviceStatus); } });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.setClearColor(0x202522);
    host.prepend(this.renderer.domElement);
    this.camera.position.set(100, 125, 145);
    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = .12;
    this.controls.minDistance = 9;
    this.controls.maxDistance = 350;
    this.controls.maxPolarAngle = Math.PI / 2.05;
    this.controls.screenSpacePanning = true;
    this.controls.addEventListener("change", this.schedule);
    this.controls.addEventListener("start", this.stopMove);
    this.scene.add(new THREE.AmbientLight(0xdce4dd, 2));
    const sun = new THREE.DirectionalLight(0xffffff, 2.1);
    sun.position.set(35, 85, 45);
    this.scene.add(sun);
    const material = (name: string, color: number) => {
      this.materials[name] = new THREE.MeshStandardMaterial({ color, roughness: .86 });
      return this.materials[name];
    };
    material("ground", 0x242b26); material("road", 0x343b40); material("pavement", 0x676d69);
    material("kerb", 0x888e88); material("stripe", 0xd7dad2); material("lane", 0xd0a45f);
    material("accent", 0xffab63); material("device", 0xe7e9e5); material("dark", 0x252a2b);
    material("marker", 0x81948a); material("warning", 0xffab63); material("link", 0xffab63);
    for (const [name, color] of [["red", 0xff373f], ["amber", 0xffb326], ["green", 0x28ed83]] as const) {
      const lit = material(name, color); lit.emissive.setHex(color); lit.emissiveIntensity = .65;
    }
    material("lampOff", 0x39403e);
    material("overlayAvailable", 0x4ab6e8); material("overlayUnknown", 0x818589); material("overlayConfigured", 0xffab63);
    this.ground = new THREE.Mesh(this.cube, this.materials.ground);
    this.ground.scale.set(300, .08, 300);
    this.ground.position.y = -.12;
    this.scene.add(this.ground, this.grid, this.root, this.simulation.group, this.vehicleSignal.group, this.pedestrianSignal.group);
    this.grid.position.y = -.065;
    this.vehicleSignal.group.visible = this.pedestrianSignal.group.visible = false;
    this.renderer.domElement.addEventListener("pointerdown", this.down);
    this.renderer.domElement.addEventListener("pointerup", this.up);
    this.renderer.domElement.addEventListener("pointercancel", this.cancel);
    this.observer = new ResizeObserver(this.resize);
    this.observer.observe(host);
    this.resize();
  }
  attach(host:HTMLDivElement,labelFor:(id:string)=>HTMLButtonElement|undefined,select:(id:string)=>void,detailChanged:(detail:"far"|"middle"|"near")=>void,deviceChanged:(status:"loading"|"loaded"|"unavailable")=>void) {
    this.observer.disconnect();this.host=host;this.labelFor=labelFor;this.select=select;this.detailChanged=detailChanged;this.deviceChanged=deviceChanged;deviceChanged(this.deviceStatus);
    this.suspended=false;this.controls.enabled=true;host.prepend(this.renderer.domElement);this.observer.observe(host);this.detailLevel=null;this.resize();
  }
  suspend() {
    this.suspended=true;this.controls.enabled=false;this.observer.disconnect();this.move=null;this.pointer=null;
    if(this.frame!==null){cancelAnimationFrame(this.frame);this.frame=null;}
    if(this.flashTimer!==null){window.clearTimeout(this.flashTimer);this.flashTimer=null;}
    this.renderer.domElement.remove();
  }
  private box(parent: THREE.Group, x: number, y: number, z: number, w: number, h: number, d: number, material: string) {
    const mesh = new THREE.Mesh(this.cube, this.materials[material]);
    mesh.position.set(x, y, z); mesh.scale.set(w, h, d); parent.add(mesh);
    return mesh;
  }
  private clearRoot() {
    for(const visual of this.visuals.values()){visual.vehicleVisual.dispose();visual.pedestrianVisual.dispose();}
    this.root.clear();
    this.visuals.clear();
    for (const geometry of this.generated) geometry.dispose();
    this.generated = [];
  }
  private buildNode(node: NetworkMapNode) {
    const p = mapPosition(node.position);
    const group = new THREE.Group(), detail = new THREE.Group();
    const geometry = node.geometry ?? DEFAULT_JUNCTION_GEOMETRY;
    const road = new THREE.Group(); group.add(road);
    road.scale.set(geometry.length / 18, 1, geometry.width / 5.8);
    road.rotation.y = -geometry.rotation_deg * Math.PI / 180;
    group.position.set(p.x, 0, p.z);
    group.userData.junctionId = node.id;
    // Each local road is independent. The crossing spans its single road axis.
    this.box(road, 0, .02, 0, 18, .12, 5.8, "road");
    const complex = geometry.shape === "four_arm" || geometry.shape === "t_junction";
    if (complex) {
      const north = geometry.shape === "four_arm";
      this.box(road, 0, .025, north ? 0 : 4.5, 5.8, .12, north ? 18 : 9, "road");
      for (const x of [-3.65, 3.65]) {
        this.box(road, x, .12, 6, 1.5, .3, 6, "pavement");
        if (north) this.box(road, x, .12, -6, 1.5, .3, 6, "pavement");
      }
    }
    for (const z of [-3.65, 3.65]) {
      if (complex && (z > 0 || geometry.shape === "four_arm")) {
        for (const x of [-6, 6]) { this.box(road, x, .12, z, 6, .3, 1.5, "pavement"); this.box(road, x, .22, Math.sign(z) * 2.94, 6, .24, .16, "kerb"); }
        continue;
      }
      this.box(road, 0, .12, z, 18, .3, 1.5, "pavement");
      this.box(road, 0, .22, Math.sign(z) * 2.94, 18, .24, .16, "kerb");
    }
    if (!complex) for (let z = -2.5; z <= 2.5; z += .72) this.box(detail, 0, .105, z, 2.4, .035, .38, "stripe");
    for (const side of [-1, 1]) {
      if (!complex) this.box(detail, side * 1.8, .11, side * 1.45, .12, .04, 2.7, "stripe");
      for (let lane = 1; lane < geometry.lanes; lane++) for (let x = 3; x < 8; x += 2.4)
        this.box(detail, side * x, .11, -2.9 + 5.8 * lane / geometry.lanes, 1.35, .035, .1, "lane");
    }
    // Explicit arrows never imply measured movement or simulator routes.
    for (const [lane,direction] of (geometry.lane_directions??[]).entries()) {
      if(direction==="unknown")continue;
      const arrow=new THREE.Group(); arrow.position.set(5,.15,-2.9+5.8*(lane+.5)/geometry.lanes);
      if(direction==="reverse")arrow.rotation.y=Math.PI;
      this.box(arrow,0,0,0,1.4,.04,.12,"stripe");
      for(const sign of [-1,1]) {const wing=this.box(arrow,.45,0,sign*.18,.65,.04,.12,"stripe");wing.rotation.y=-sign*.65;}
      detail.add(arrow);
    }
    // Fixtures use the road's rotation, but not its non-uniform scale. Their
    // positions and headings are local schematic units, not calibration.
    const fixtures = new THREE.Group();
    fixtures.rotation.y = road.rotation.y;
    group.add(fixtures);
    for(const sensor of geometry.sensors??[]) {
      const mount=new THREE.Group(); mount.position.set(sensor.x,0,sensor.z);mount.rotation.y=sensor.heading_deg*Math.PI/180;
      this.box(mount,0,sensor.height/2,0,.16,sensor.height,.16,"kerb");
      const body=new THREE.Group();body.name="mesh-device-body";body.position.y=sensor.height;
      this.populateDevice(body);mount.add(body);
      this.box(mount,0,.16,.85,.08,.03,1.2,"accent");fixtures.add(mount);
    }
    const signals = new THREE.Group(); fixtures.add(signals);
    const vehicleVisual=makeSignalVisual("vehicle"),pedestrianVisual=makeSignalVisual("pedestrian");
    vehicleVisual.group.position.set(2.1,.15,-3.8);vehicleVisual.group.rotation.y=Math.PI/2;
    pedestrianVisual.group.position.set(-2.1,.15,3.8);pedestrianVisual.group.rotation.y=Math.PI;
    signals.add(vehicleVisual.group,pedestrianVisual.group);
    road.add(detail);
    const marker = new THREE.Mesh(this.disc, this.materials.marker);
    marker.position.y = .25; marker.scale.set(1.6, .3, 1.6);
    const ring = new THREE.Mesh(this.ringGeometry, this.materials.accent);
    ring.rotation.x = -Math.PI / 2; ring.position.y = .04; ring.scale.setScalar(Math.max(10.5, geometry.length / 2 + 1));
    group.add(marker, ring);
    this.root.add(group);
    group.updateMatrixWorld(true);
    const bounds=new THREE.Box3().setFromObject(group).getBoundingSphere(new THREE.Sphere());
    this.visuals.set(node.id, { bounds, group, detail, signals, marker, ring, vehicleVisual, pedestrianVisual });
  }
  private buildLinks(links: MapLink[]) {
    const positions = new Map(this.nodes.map(node => [node.id, mapPosition(node.position)]));
    for (const link of links) {
      const from = positions.get(link.source_intersection_id), to = positions.get(link.destination_intersection_id);
      if (!from || !to || !link.enabled) continue;
      const geometry = new THREE.BufferGeometry().setFromPoints([
        new THREE.Vector3(from.x, .16, from.z), new THREE.Vector3(to.x, .16, to.z),
      ]);
      this.generated.push(geometry);
      const material = new THREE.LineDashedMaterial({ color: 0xffab63, dashSize: 1.2, gapSize: 1.1, transparent: true, opacity: .75 });
      const line = new THREE.Line(geometry, material);
      line.computeLineDistances();
      line.userData.link = true;
      line.visible = this.linksVisible;
      this.root.add(line);
      this.linkMaterials.push(material);
      const dx = to.x - from.x, dz = to.z - from.z, length = Math.hypot(dx, dz);
      if (length > 1) {
        const ux = dx / length, uz = dz / length, tip = new THREE.Vector3(from.x + dx * .65, .22, from.z + dz * .65);
        const arrowGeometry = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(tip.x - ux * 2 - uz, tip.y, tip.z - uz * 2 + ux), tip, new THREE.Vector3(tip.x - ux * 2 + uz, tip.y, tip.z - uz * 2 - ux)]);
        this.generated.push(arrowGeometry);
        const arrowMaterial = new THREE.LineBasicMaterial({ color: 0xffab63 });
        this.linkMaterials.push(arrowMaterial);
        const arrow = new THREE.Line(arrowGeometry, arrowMaterial);
        arrow.userData.link = true; arrow.visible = this.linksVisible; this.root.add(arrow);
      }
    }
  }
  private linkMaterials: THREE.Material[] = [];
  update(nodes: NetworkMapNode[], links: MapLink[], selected: string | null, linksVisible: boolean, overlay: MapOverlay = "overview") {
    const key = mapStructureKey(nodes, links);
    const first = this.nodes.length === 0;
    this.nodes = nodes; this.selected = selected; this.linksVisible = linksVisible; this.overlay = overlay;
    this.linked = new Set(links.filter(link => link.enabled).flatMap(link => [link.source_intersection_id, link.destination_intersection_id]));
    if (key !== this.structure) {
      this.structure = key;
      this.clearRoot();
      for (const material of this.linkMaterials) material.dispose();
      this.linkMaterials = [];
      nodes.forEach(node => this.buildNode(node));
      this.buildLinks(links);
      if (first && nodes.length && !this.poseRestored) this.fit(false);
    }
    this.root.children.filter(item => item.userData.link).forEach(item => { item.visible = linksVisible; });
    this.schedule();
  }
  updateSimulation(input: MapSimulation | null, nodes: NetworkMapNode[]) {
    this.simulation.update(input, nodes, performance.now()); this.schedule();
  }
  private resize = () => {
    if (this.disposed) return;
    const { clientWidth: w, clientHeight: h } = this.host;
    if (!w || !h) return;
    this.camera.aspect = w / h; this.camera.updateProjectionMatrix();
    this.renderer.setSize(w, h);
    this.schedule();
  };
  private stopMove = () => { this.move = null; };
  private go(target: THREE.Vector3, position: THREE.Vector3, animate = true) {
    if (animate && !this.reducedMotion.matches) this.move = { target, position };
    else { this.controls.target.copy(target); this.camera.position.copy(position); this.controls.update(); }
    this.schedule();
  }
  fit(animate = true) {
    const bounds = new THREE.Box3();
    for (const node of this.nodes) {
      const p = mapPosition(node.position);
      const geometry = node.geometry ?? DEFAULT_JUNCTION_GEOMETRY;
      const radius = Math.max(10, geometry.length * .6, geometry.width * 1.1, geometry.shape && geometry.shape !== "midblock" ? geometry.width * 1.8 : 0);
      bounds.expandByPoint(new THREE.Vector3(p.x - radius, 0, p.z - radius));
      bounds.expandByPoint(new THREE.Vector3(p.x + radius, 0, p.z + radius));
    }
    if (bounds.isEmpty()) bounds.set(new THREE.Vector3(-20, 0, -20), new THREE.Vector3(20, 0, 20));
    const center = bounds.getCenter(new THREE.Vector3());
    const radius = bounds.getSize(new THREE.Vector3()).length() / 2;
    const distance = Math.min(340, Math.max(24, radius * 1.35 / Math.tan(THREE.MathUtils.degToRad(22.5)) / Math.min(1, this.camera.aspect)));
    const direction = this.camera.position.clone().sub(this.controls.target).normalize();
    this.go(center, center.clone().addScaledVector(direction, distance), animate);
  }
  snapshotPose():MapPose {
    return {position:this.camera.position.toArray() as [number,number,number],target:this.controls.target.toArray() as [number,number,number]};
  }
  restorePose(pose:MapPose) {
    if(![...pose.position,...pose.target].every(Number.isFinite))return;
    const position=new THREE.Vector3(...pose.position),target=new THREE.Vector3(...pose.target);
    if(position.distanceTo(target)<9 || position.distanceTo(target)>350)return;
    this.poseRestored=true;this.go(target,position,false);
  }
  focus(id: string) {
    const node = this.nodes.find(item => item.id === id);
    if (!node) return;
    const p = mapPosition(node.position), target = new THREE.Vector3(p.x, 0, p.z);
    const direction = this.camera.position.clone().sub(this.controls.target).normalize();
    this.go(target, target.clone().addScaledVector(direction, Math.max(27, (node.geometry?.length ?? 18) * 1.6)));
  }
  view(plan: boolean) {
    const distance = this.camera.position.distanceTo(this.controls.target);
    const direction = plan ? new THREE.Vector3(0, 1, .001) : new THREE.Vector3(.65, 1, 1.25).normalize();
    this.go(this.controls.target.clone(), this.controls.target.clone().addScaledVector(direction, distance));
  }
  key(key: string): boolean {
    const offset = this.camera.position.clone().sub(this.controls.target);
    if (key === "+" || key === "=" || key === "-") {
      offset.multiplyScalar(key === "-" ? 1.2 : 1 / 1.2);
      offset.setLength(THREE.MathUtils.clamp(offset.length(), 9, 350));
      this.go(this.controls.target.clone(), this.controls.target.clone().add(offset));
      return true;
    }
    const direction: Record<string, [number, number]> = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
    if (key === "Home") { this.fit(); return true; }
    if (!direction[key]) return false;
    const [x, z] = direction[key], step = offset.length() * .05;
    const right = new THREE.Vector3().setFromMatrixColumn(this.camera.matrix, 0).setY(0).normalize();
    const forward = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), right).negate();
    const delta = right.multiplyScalar(x * step).addScaledVector(forward, z * step);
    this.go(this.controls.target.clone().add(delta), this.camera.position.clone().add(delta));
    return true;
  }
  positionAt(clientX: number, clientY: number): { x: number; y: number } | null {
    const rect = this.renderer.domElement.getBoundingClientRect();
    if (!rect.width || !rect.height) return null;
    this.raycaster.setFromCamera(new THREE.Vector2((clientX - rect.left) / rect.width * 2 - 1, -(clientY - rect.top) / rect.height * 2 + 1), this.camera);
    const point = new THREE.Vector3();
    if (!this.raycaster.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), point)) return null;
    return { x: Math.round(THREE.MathUtils.clamp(point.x / 1.3 + 50, 5, 95)),
      y: Math.round(THREE.MathUtils.clamp(point.z / 1.3 + 50, 5, 95)) };
  }
  private down = (e: PointerEvent) => { this.pointer = { x: e.clientX, y: e.clientY }; };
  private cancel = () => { this.pointer = null; };
  private up = (e: PointerEvent) => {
    const p = this.pointer; this.pointer = null;
    if (!p || e.button !== 0 || Math.hypot(e.clientX - p.x, e.clientY - p.y) > 5) return;
    const rect = this.renderer.domElement.getBoundingClientRect();
    this.raycaster.setFromCamera(new THREE.Vector2((e.clientX - rect.left) / rect.width * 2 - 1, -(e.clientY - rect.top) / rect.height * 2 + 1), this.camera);
    const hit = this.raycaster.intersectObjects([...this.visuals.values()].filter(v=>v.group.visible).map(v => v.group), true).find(hit=>{
      let object:THREE.Object3D|null=hit.object;
      while(object){if(!object.visible)return false;object=object.parent;}
      return true;
    });
    let object: THREE.Object3D | null = hit?.object ?? null;
    while (object && !object.userData.junctionId) object = object.parent;
    if (object) this.select(String(object.userData.junctionId));
  };
  private schedule = () => {
    if (!this.disposed && !this.suspended && this.frame === null) this.frame = requestAnimationFrame(this.render);
  };
  private render = () => {
    this.frame = null;
    if (this.disposed || this.suspended) return;
    if (this.move) {
      this.controls.target.lerp(this.move.target, .22); this.camera.position.lerp(this.move.position, .22);
      if (this.camera.position.distanceTo(this.move.position) < .025 && this.controls.target.distanceTo(this.move.target) < .025) {
        this.camera.position.copy(this.move.position); this.controls.target.copy(this.move.target); this.move = null;
      } else this.schedule();
    }
    this.controls.update();
    const distance = this.camera.position.distanceTo(this.controls.target);
    const detail = mapDetailLevel(distance);
    if (detail !== this.detailLevel) { this.detailLevel=detail; this.detailChanged(detail); }
    const far = detail==="far", near = detail==="near";
    const selected = this.nodes.find(node => node.id === this.selected);
    this.camera.updateMatrixWorld();
    this.frustum.setFromProjectionMatrix(this.projection.multiplyMatrices(this.camera.projectionMatrix,this.camera.matrixWorldInverse));
    for (const node of this.nodes) {
      const v = this.visuals.get(node.id);
      if (!v) continue;
      v.group.visible=this.frustum.intersectsSphere(v.bounds);
      if(!v.group.visible)continue;
      v.group.children.forEach(child => { if (child !== v.marker && child !== v.ring) child.visible = !far; });
      v.marker.visible = far || this.overlay !== "overview";
      v.marker.material = this.materials[overlayMarker(node, this.overlay, this.linked.has(node.id))];
      v.ring.visible = node.id === this.selected || node.warning;
      v.signals.visible = (!node.geometry?.shape || node.geometry.shape === "midblock") && !(node.id === this.selected && near && !customGeometry(node.geometry));
      const aspects = phaseAspects(node.observed ? node.phase : null);
      const pedestrianAspect=aspects.pedestrian==="flashing_green"?(this.reducedMotion.matches || Math.floor(performance.now()/500)%2===0?"green":null):aspects.pedestrian;
      v.vehicleVisual.setAspect(aspects.vehicle);v.pedestrianVisual.setAspect(pedestrianAspect);
    }
    this.vehicleSignal.group.visible = this.pedestrianSignal.group.visible = Boolean(selected && near && this.visuals.get(selected.id)?.group.visible && !customGeometry(selected.geometry));
    if (selected && near && this.visuals.get(selected.id)?.group.visible && !customGeometry(selected.geometry)) {
      const p = mapPosition(selected.position), aspects = phaseAspects(selected.observed ? selected.phase : null);
      this.vehicleSignal.group.position.set(p.x + 2, .15, p.z - 3.8);
      this.pedestrianSignal.group.position.set(p.x - 2, .15, p.z + 3.8);
      this.vehicleSignal.group.rotation.y = Math.PI / 2;
      this.pedestrianSignal.group.rotation.y = Math.PI;
      this.vehicleSignal.setAspect(aspects.vehicle); this.pedestrianSignal.setAspect(aspects.pedestrian==="flashing_green"?(this.reducedMotion.matches || Math.floor(performance.now()/500)%2===0?"green":null):aspects.pedestrian);
    }
    if(!far && !this.reducedMotion.matches && this.flashTimer===null && this.nodes.some(node=>this.visuals.get(node.id)?.group.visible&&node.observed&&node.phase==="pedestrian_flashing")) {
      this.flashTimer=window.setTimeout(()=>{this.flashTimer=null;this.schedule();},500);
    }
    const simulationVisible = !far && Boolean(this.simulation.junctionId && this.visuals.get(this.simulation.junctionId)?.group.visible);
    this.simulation.group.visible = simulationVisible;
    if (simulationVisible && this.simulation.render(performance.now())) this.schedule();
    this.renderer.render(this.scene, this.camera);
    const width = this.host.clientWidth, height = this.host.clientHeight;
    const occupied: { x: number; y: number; w: number; h: number }[] = [];
    const ordered = [...this.nodes].sort((a, b) => Number(b.id === this.selected) - Number(a.id === this.selected) || Number(b.warning) - Number(a.warning));
    for (const node of ordered) {
      const label = this.labelFor(node.id);
      if (!label) continue;
      const p = mapPosition(node.position), point = new THREE.Vector3(p.x, far ? 1 : 1.5, p.z).project(this.camera);
      const x = (point.x + 1) * width / 2, y = (1 - point.y) * height / 2;
      const w = label.offsetWidth || 110, h = label.offsetHeight || 30;
      const box = { x: x - w / 2, y: y - h - 8, w, h };
      const overlaps = occupied.some(r => box.x < r.x + r.w + 4 && box.x + w + 4 > r.x && box.y < r.y + r.h + 4 && box.y + h + 4 > r.y);
      const visible = point.z > -1 && point.z < 1 && x >= 0 && x <= width && y >= 0 && y <= height && (!overlaps || node.id === this.selected);
      label.style.visibility = visible ? "visible" : "hidden";
      if (visible) {
        label.style.left = x + "px"; label.style.top = y - 8 + "px"; occupied.push(box);
      }
    }
  };
  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    if (this.frame !== null) cancelAnimationFrame(this.frame);
    this.observer.disconnect(); this.controls.removeEventListener("change", this.schedule);
    if(this.flashTimer!==null)window.clearTimeout(this.flashTimer);
    this.controls.removeEventListener("start", this.stopMove); this.controls.dispose();
    const canvas = this.renderer.domElement;
    canvas.removeEventListener("pointerdown", this.down); canvas.removeEventListener("pointerup", this.up);
    canvas.removeEventListener("pointercancel", this.cancel); canvas.remove();
    this.clearRoot(); this.linkMaterials.forEach(m => m.dispose());
    this.vehicleSignal.dispose(); this.pedestrianSignal.dispose(); this.simulation.dispose();
    if (this.deviceAsset) { this.disposeDeviceAsset(this.deviceAsset); this.deviceAsset=null; }
    this.grid.geometry.dispose();
    (Array.isArray(this.grid.material) ? this.grid.material : [this.grid.material]).forEach(m => m.dispose());
    this.cube.dispose(); this.disc.dispose(); this.ringGeometry.dispose();
    Object.values(this.materials).forEach(m => m.dispose()); this.renderer.dispose(); this.renderer.forceContextLoss();
  }
}
