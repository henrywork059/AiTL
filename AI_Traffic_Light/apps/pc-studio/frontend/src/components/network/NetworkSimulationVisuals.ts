import * as THREE from "three";
import type { SimulationScene } from "../../lib/remoteCameraApi";
import { VehicleGeometryPool, makeVehicleVisual, disposeVehicleVisual, vehicleSignature, type VehicleVisual } from "../vehicleMeshes";
import { makePedestrianVisual, disposePedestrianVisual, setPedestrianGait, type PedestrianVisual } from "../pedestrianMeshes";
import { VehicleMotion, mirroredYaw } from "../vehicleMotion";
import { PedestrianMotion } from "../pedestrianMotion";
import { worldPoint } from "../roadGeometry";
import { mapPosition, type NetworkMapNode } from "../../lib/networkMapModel";

export type MapSimulation = { junctionId: string; scene: SimulationScene };

/** Displays only source-qualified synthetic scene positions in the shared map. */
export class NetworkSimulationVisuals {
  readonly group = new THREE.Group();
  private pool = new VehicleGeometryPool();
  private box = new THREE.BoxGeometry(1, 1, 1);
  private sphere = new THREE.SphereGeometry(1, 10, 8);
  private vehicles = new Map<string, VehicleVisual>();
  private people = new Map<string, PedestrianVisual>();
  private motion = new VehicleMotion();
  private pedestrianMotion = new PedestrianMotion();
  private scope = "";
  private scene: SimulationScene | null = null;
  private origin = { x: 0, z: 0 };
  junctionId: string | null = null;

  update(input: MapSimulation | null, nodes: NetworkMapNode[], now: number) {
    const node = nodes.find(item => item.id === input?.junctionId && item.observed);
    const scene = node && input?.scene.observation?.observation_kind === "synthetic_ground_truth" &&
      input.scene.source_id === input.scene.observation.source_id ? input.scene : null;
    const scope = scene ? JSON.stringify([input?.junctionId, scene.source_id, scene.observation?.epoch, scene.observation?.generation]) : "";
    if (scope !== this.scope) { this.clear(); this.scope = scope; }
    this.scene = scene;
    this.junctionId = scene && node ? node.id : null;
    if (!scene || !node) return;
    this.origin = mapPosition(node.position);
    this.motion.update(scene, now); this.pedestrianMotion.update(scene, now);
    const vehicleIds = new Set<string>(), personIds = new Set<string>();
    for (const vehicle of scene.vehicles) {
      if (!this.motion.pose(vehicle.id, now)) continue;
      vehicleIds.add(vehicle.id);
      let visual = this.vehicles.get(vehicle.id);
      if (visual && visual.signature !== vehicleSignature(vehicle)) {
        disposeVehicleVisual(visual); this.vehicles.delete(vehicle.id); visual = undefined;
      }
      if (!visual) {
        visual = makeVehicleVisual(vehicle, this.pool);
        visual.group.scale.setScalar(.045); this.vehicles.set(vehicle.id, visual); this.group.add(visual.group);
      }
    }
    for (const person of scene.pedestrians) {
      if (!this.pedestrianMotion.pose(person.id, now)) continue;
      personIds.add(person.id);
      let visual = this.people.get(person.id);
      if (visual && visual.color !== person.color) { disposePedestrianVisual(visual); this.people.delete(person.id); visual = undefined; }
      if (!visual) {
        visual = makePedestrianVisual(person, this.box, this.sphere);
        visual.group.scale.setScalar(.034); this.people.set(person.id, visual); this.group.add(visual.group);
      }
    }
    for (const [id, visual] of this.vehicles) if (!vehicleIds.has(id)) { disposeVehicleVisual(visual); this.vehicles.delete(id); }
    for (const [id, visual] of this.people) if (!personIds.has(id)) { disposePedestrianVisual(visual); this.people.delete(id); }
  }
  render(now: number) {
    if (!this.scene) return false;
    const source = this.scene.source_id;
    const position = (x: number, y: number) => {
      const p = worldPoint(x * 1280 / this.scene!.width, y * 720 / this.scene!.height, source);
      return { x: this.origin.x + p.x / 1280 * 18, z: this.origin.z + (p.z - 42) / 446 * 5.8 };
    };
    for (const [id, visual] of this.vehicles) {
      const pose = this.motion.pose(id, now); if (!pose) continue;
      const p = position(pose.x, pose.y); visual.group.position.set(p.x, .12, p.z);
      visual.group.rotation.y = mirroredYaw(pose.heading, source);
    }
    for (const [id, visual] of this.people) {
      const pose = this.pedestrianMotion.pose(id, now); if (!pose) continue;
      const p = position(pose.x, pose.y); visual.group.position.set(p.x, .25, p.z);
      visual.group.rotation.y = mirroredYaw(pose.direction * Math.PI / 2, source);
      setPedestrianGait(visual, pose.swing);
    }
    return this.motion.isAnimating(now) || this.pedestrianMotion.isAnimating(now);
  }
  private clear() {
    for (const v of this.vehicles.values()) disposeVehicleVisual(v);
    for (const p of this.people.values()) disposePedestrianVisual(p);
    this.vehicles.clear(); this.people.clear(); this.motion.clear(); this.pedestrianMotion.clear();
  }
  dispose() { this.clear(); this.pool.dispose(); this.box.dispose(); this.sphere.dispose(); this.group.removeFromParent(); }
}
