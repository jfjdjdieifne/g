export async function createFilm(S, cfg) {
  const T = S.THREE;
  const { scene, camera, mesh, material, roundedBox, line, text } = S;
  const C = cfg.cues;
  const lerp = (a, b, t) => a + (b - a) * t;
  const clamp = x => Math.max(0, Math.min(1, x));
  const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
  const V = (x, y, z) => new T.Vector3(x, y, z);
  const mixV = (a, b, t) => a.clone().lerp(b, ease(t));

  const floor = mesh(new T.PlaneGeometry(100, 70), material("#0b1a28", { roughness: 0.94 }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.9;
  floor.receiveShadow = true;

  const platformMat = material("#142a3b", { metalness: 0.38, roughness: 0.48 });
  const edgeMat = material("#42657a", { metalness: 0.62, roughness: 0.28 });
  const darkMat = material("#07121d", { metalness: 0.22, roughness: 0.4 });
  const silver = material("#8298a6", { metalness: 0.78, roughness: 0.27 });
  const screenMat = material("#071f32", { metalness: 0.3, roughness: 0.18, emissive: "#06233a", emissiveIntensity: 0.65 });
  const cyan = material("#66d9f2", { emissive: "#1a9fc9", emissiveIntensity: 1.7, roughness: 0.22 });
  const amber = material("#f3b86b", { emissive: "#bd6b22", emissiveIntensity: 1.25, roughness: 0.3 });
  const white = material("#dce8ed", { roughness: 0.38, metalness: 0.18 });
  const cableMat = material("#315b73", { emissive: "#0b263a", emissiveIntensity: 0.28, roughness: 0.65 });

  function box(w, h, d, mat, parent, x, y, z, radius = 0.06) {
    const o = mesh(roundedBox(w, h, d, radius), mat, parent);
    o.position.set(x, y, z);
    return o;
  }
  function tube(points, mat, radius = 0.045, parent = scene) {
    const curve = new T.CatmullRomCurve3(points.map(p => Array.isArray(p) ? V(...p) : p));
    return mesh(new T.TubeGeometry(curve, 72, radius, 8, false), mat, parent);
  }

  // Laptop: a physical object, not a flat icon.
  const laptop = new T.Group();
  scene.add(laptop);
  box(4.2, 0.22, 2.8, silver, laptop, 0, 0, 0, 0.12);
  box(3.9, 0.035, 2.45, darkMat, laptop, 0, 0.135, 0, 0.05);
  const keys = material("#536a78", { roughness: 0.72 });
  for (let row = 0; row < 4; row++) {
    for (let col = 0; col < 13; col++) {
      box(0.19, 0.025, 0.24, keys, laptop, -1.65 + col * 0.275, 0.17, -0.84 + row * 0.29, 0.025);
    }
  }
  const hinge = box(3.75, 0.12, 0.12, edgeMat, laptop, 0, 0.22, -1.29, 0.035);
  const lid = new T.Group();
  laptop.add(lid);
  lid.position.set(0, 0.25, -1.28);
  const panel = box(4.0, 2.65, 0.16, silver, lid, 0, 1.27, -0.02, 0.12);
  const screen = box(3.72, 2.36, 0.035, screenMat, lid, 0, 1.27, 0.075, 0.045);
  box(0.52, 0.035, 0.025, cyan, lid, 0, 1.27, 0.1, 0.012);

  // Router chassis, front ports and two upright antennas.
  const router = new T.Group();
  scene.add(router);
  box(3.7, 1.0, 2.45, platformMat, router, 0, 0.1, 0, 0.22);
  box(3.45, 0.12, 2.2, edgeMat, router, 0, 0.66, 0, 0.08);
  for (let i = 0; i < 8; i++) {
    const port = mesh(new T.BoxGeometry(0.24, 0.18, 0.08), darkMat, router);
    port.position.set(-1.32 + i * 0.38, 0.04, 1.25);
    const glow = mesh(new T.SphereGeometry(0.065, 16, 12), i % 2 ? cyan : amber, router);
    glow.position.set(-1.32 + i * 0.38, 0.4, 1.29);
  }
  for (const x of [-1.25, 1.25]) {
    const antenna = mesh(new T.CylinderGeometry(0.055, 0.08, 2.1, 16), silver, router);
    antenna.position.set(x, 1.55, -0.8);
    antenna.rotation.z = x < 0 ? -0.14 : 0.14;
  }

  // Three distinct server racks, each with depth, vents, trays and live indicators.
  const servers = [];
  for (let i = 0; i < 3; i++) {
    const rack = new T.Group();
    scene.add(rack);
    rack.position.set(13.5, 0, (i - 1) * 5.0);
    box(3.0, 7.3, 2.8, darkMat, rack, 0, 2.75, 0, 0.12);
    box(2.75, 7.05, 0.12, silver, rack, 0, 2.75, 1.43, 0.06);
    box(2.52, 6.78, 0.08, darkMat, rack, 0, 2.75, 1.52, 0.035);
    for (let j = 0; j < 8; j++) {
      box(2.3, 0.56, 0.12, platformMat, rack, 0, 0.0 + j * 0.83, 1.61, 0.035);
      for (let k = 0; k < 5; k++) {
        const vent = mesh(new T.BoxGeometry(0.075, 0.25, 0.035), edgeMat, rack);
        vent.position.set(-0.78 + k * 0.16, 0.0 + j * 0.83, 1.69);
      }
      const led = mesh(new T.SphereGeometry(0.055, 12, 8), i === 1 ? cyan : amber, rack);
      led.position.set(0.9, 0.0 + j * 0.83, 1.72);
    }
    servers.push(rack);
  }

  // Platforms establish one coherent world and allow the camera to travel through it.
  const sourceDeck = mesh(new T.BoxGeometry(7.0, 0.3, 6.2), platformMat);
  sourceDeck.position.set(-11.0, -0.48, 0);
  const routerDeck = mesh(new T.BoxGeometry(6.3, 0.3, 6.0), platformMat);
  routerDeck.position.set(0, -0.48, 0);
  for (let i = 0; i < 3; i++) {
    const deck = mesh(new T.BoxGeometry(5.0, 0.3, 4.3), platformMat);
    deck.position.set(13.5, -0.48, (i - 1) * 5.0);
  }

  // Cables have actual depth and connect the devices through the same space.
  const sourceCurve = new T.CatmullRomCurve3([V(-8.6, 0.55, 0), V(-6.5, 0.72, 0), V(-4.2, 0.62, 0), V(-2.0, 0.55, 0)]);
  const sourceCable = mesh(new T.TubeGeometry(sourceCurve, 72, 0.11, 8, false), cableMat);
  const branchPaths = [
    [V(1.85, 0.12, 0.0), V(4.2, 0.55, -1.2), V(7.4, 0.8, -4.8), V(12.0, 0.7, -5.0)],
    [V(1.85, 0.12, 0.0), V(4.7, 0.65, 0.0), V(8.5, 0.7, 0.0), V(12.0, 0.7, 0.0)],
    [V(1.85, 0.12, 0.0), V(4.2, 0.55, 1.2), V(7.4, 0.8, 4.8), V(12.0, 0.7, 5.0)]
  ];
  const curves = branchPaths.map(points => new T.CatmullRomCurve3(points));
  for (const curve of curves) {
    const cable = mesh(new T.TubeGeometry(curve, 80, 0.095, 8, false), cableMat);
    cable.castShadow = false;
  }

  // Data packets are 3D objects with a bright core and a softer halo.
  function makePacket(color) {
    const group = new T.Group();
    scene.add(group);
    const core = mesh(new T.BoxGeometry(0.42, 0.28, 0.34), color, group);
    const halo = mesh(new T.SphereGeometry(0.38, 18, 12), material("#ffffff", {
      transparent: true, opacity: 0.16, emissive: "#ffffff", emissiveIntensity: 0.5,
      depthWrite: false, roughness: 0.15
    }), group);
    return { group, core, halo };
  }
  const packetFleet = [makePacket(cyan), makePacket(amber), makePacket(cyan)];
  const response = makePacket(amber);
  const arrivalGlow = mesh(new T.SphereGeometry(1.0, 24, 16), material("#6ce8d0", {
    transparent: true, opacity: 0.0, emissive: "#26c9a9", emissiveIntensity: 1.4,
    depthWrite: false
  }), servers[1]);
  arrivalGlow.position.set(0, 2.8, 1.9);

  const sourcePoint = t => sourceCurve.getPoint(ease(t));
  function placePacket(packet, point, scale = 1) {
    packet.group.position.copy(point);
    packet.group.scale.setScalar(scale);
  }
  const cameraShots = [
    { p: V(-17.5, 7.2, 18), look: V(-10.5, 1.3, 0) },
    { p: V(-6.0, 5.0, 16), look: V(-1.5, 0.9, 0) },
    { p: V(1.5, 7.5, 13.5), look: V(4.0, 1.2, 0) },
    { p: V(11.0, 9.0, 13.0), look: V(13.5, 2.7, 0) },
    { p: V(-1.0, 6.0, 17.0), look: V(-7.0, 1.1, 0) }
  ];
  const cameraSegments = [
    [0, 3.25], [3.25, 4.65], [4.65, 7.25], [7.25, 10]
  ];

  function seek(t) {
    const time = Math.max(0, Math.min(cfg.duration, t));
    laptop.position.set(-11.0, 0, 0);
    router.position.set(0, 0, 0);

    const sourceEnd = C.router + 0.8;
    packetFleet.forEach((packet, i) => {
      const sourceStart = C.leave + i * 0.34;
      if (time >= sourceStart && time < C.split) {
        packet.group.visible = true;
        const u = ease((time - sourceStart) / (sourceEnd - sourceStart));
        placePacket(packet, sourcePoint(u));
      } else if (time >= C.split && time <= C.arrive + 0.4) {
        packet.group.visible = true;
        const routeProgress = ease((time - C.split) / (C.arrive - C.split));
        placePacket(packet, curves[i].getPoint(routeProgress), 1.0 + 0.08 * Math.sin(time * 8 + i));
      } else {
        packet.group.visible = false;
      }
    });

    arrivalGlow.material.opacity = time >= C.arrive ? 0.28 * (1 - ease((time - C.arrive) / 1.0)) : 0.0;
    response.group.visible = time >= C.return;
    if (response.group.visible) {
      const u = ease((time - C.return) / (cfg.duration - C.return));
      placePacket(response, V(13.0, 1.3, 0).lerp(V(-9.0, 1.0, 0), u), 0.9);
    }

    const phase = time < 3.25 ? 0 : time < 4.65 ? 1 : time < 7.25 ? 2 : 3;
    const [a, b] = cameraSegments[phase];
    const u = ease((time - a) / (b - a));
    const shotA = cameraShots[phase];
    const shotB = cameraShots[phase + 1];
    camera.position.copy(mixV(shotA.p, shotB.p, u));
    camera.lookAt(mixV(shotA.look, shotB.look, u));
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld();

    let heading = "";
    let detail = "";
    if (time < C.router) {
      heading = "A MESSAGE LEAVES YOUR DEVICE";
      detail = "The first handoff begins at an endpoint.";
    } else if (time < C.split) {
      heading = "A ROUTER CHOOSES THE NEXT HOP";
      detail = "It forwards the packet toward its destination.";
    } else if (time < C.arrive) {
      heading = "PACKETS CAN TAKE DIFFERENT PATHS";
      detail = "This branching route is an illustration, not a live trace.";
    } else {
      heading = "THE DESTINATION RECEIVES THE DATA";
      detail = "A response can travel back toward the sender.";
    }
    text({ heading, detail, x: 74, y: 66, size: 48, opacity: 1 });
    const fade = 1 - ease((time - 9.45) / 0.55);
    for (const id of ["stage", "annotations", "title", "subtitle", "disclosure"]) {
      const el = document.querySelector("#" + id);
      if (el) el.style.opacity = id === "title" ? fade : fade;
    }
  }

  seek(0);
  return {
    seek,
    stats: () => ({
      renderer: "Three.js WebGL",
      scene: "continuous endpoint-router-server world",
      packetBranches: 3,
      livePhysicsSimulation: false,
      modelStatus: "authored illustrative scene; not a live network trace"
    })
  };
}
