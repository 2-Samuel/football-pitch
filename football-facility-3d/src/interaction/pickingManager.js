import * as THREE from "three";
import { resolveZoneFromObject } from "../scene/facilityZones.js";

export class PickingManager {
  constructor(domElement, camera, pickables, onSelectZone, onFocusZone) {
    this.domElement = domElement;
    this.camera = camera;
    this.pickables = pickables;
    this.onSelectZone = onSelectZone;
    this.onFocusZone = onFocusZone;

    this.raycaster = new THREE.Raycaster();
    this.pointer = new THREE.Vector2();
    this.downPos = { x: 0, y: 0 };

    domElement.addEventListener("pointerdown", (e) => {
      this.downPos.x = e.clientX;
      this.downPos.y = e.clientY;
    });

    domElement.addEventListener("pointerup", (e) => {
      if (e.button !== 0) return;
      const dx = e.clientX - this.downPos.x;
      const dy = e.clientY - this.downPos.y;
      if (Math.hypot(dx, dy) > 5) return; // Ignore orbit drags
      const zone = this._pickZone(e.clientX, e.clientY);
      if (zone) {
        this.onSelectZone(zone);
      }
    });

    domElement.addEventListener("dblclick", (e) => {
      const zone = this._pickZone(e.clientX, e.clientY);
      if (zone) {
        this.onSelectZone(zone);
        this.onFocusZone(zone);
      }
    });
  }

  _pickZone(clientX, clientY) {
    const rect = this.domElement.getBoundingClientRect();
    this.pointer.x = ((clientX - rect.left) / rect.width) * 2 - 1;
    this.pointer.y = -((clientY - rect.top) / rect.height) * 2 + 1;
    this.raycaster.setFromCamera(this.pointer, this.camera);

    const hits = this.raycaster.intersectObjects(this.pickables, true);
    for (const hit of hits) {
      const zone = resolveZoneFromObject(hit.object);
      if (zone) return zone;
    }
    return null;
  }
}
