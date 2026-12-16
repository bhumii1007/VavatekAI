
import json
from flask import Flask, request, jsonify, render_template_string

from agent.planner import PlannerAgent
from agent.llm_client import LLMClient

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>VAVATEK AI | 3D Navigation</title>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
  }
}
</script>

<style>
* { box-sizing: border-box; }
body {
  margin: 0;
  background: #080d19;
  color: #e5e7eb;
  font-family: Arial, sans-serif;
}
header {
  padding: 20px 5%;
  display: flex;
  justify-content: space-between;
  border-bottom: 1px solid #243047;
  background: #0d1525;
}
.logo { color: #60a5fa; font-size: 23px; font-weight: bold; }
.status { color: #4ade80; font-size: 13px; }
main { max-width: 1250px; margin: 35px auto; padding: 0 20px; }
h1 { font-size: 30px; margin-bottom: 8px; }
.sub { color: #94a3b8; margin-bottom: 28px; }
.panel {
  background: #111c30;
  border: 1px solid #263650;
  border-radius: 14px;
  padding: 22px;
  margin-bottom: 22px;
}
.controls {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 15px;
}
label { display: block; color: #aab8ca; margin-bottom: 8px; font-size: 13px; }
select, input {
  width: 100%; padding: 12px;
  border-radius: 8px; border: 1px solid #34445c;
  background: #080d19; color: white;
}
button {
  padding: 13px 20px; border: 0; border-radius: 8px;
  background: #2563eb; color: white; font-weight: bold;
  cursor: pointer; margin-top: 18px;
}
button:hover { background: #1d4ed8; }
button:disabled { opacity: .5; cursor: wait; }
#message { color: #93c5fd; margin-top: 14px; }
.stats {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px;
}
.stat { background: #080d19; padding: 18px; border-radius: 10px; }
.stat small { color: #94a3b8; }
.stat h2 { color: #60a5fa; margin-bottom: 0; }
#scene3d {
  height: 500px; width: 100%;
  background: #080d19; border-radius: 10px;
  overflow: hidden; position: relative;
}
#scene3d canvas { display: block; width: 100%; height: 100%; }
.hint { color: #94a3b8; font-size: 12px; margin-top: 12px; }
.legend { display: flex; flex-wrap: wrap; gap: 18px; margin-top: 14px; }
.legend span { font-size: 12px; color: #cbd5e1; }
.dot {
  display: inline-block; width: 9px; height: 9px;
  border-radius: 50%; margin-right: 6px;
}
.route {
  background: #080d19; padding: 16px; margin-top: 12px;
  border-radius: 9px; border-left: 3px solid #60a5fa;
  overflow-wrap: anywhere;
}
.route p { color: #aab8ca; font-size: 13px; line-height: 1.6; }
footer { text-align: center; padding: 25px; color: #64748b; }
@media(max-width:700px) {
  .controls, .stats { grid-template-columns: 1fr; }
  #scene3d { height: 380px; }
  h1 { font-size: 24px; }
}
</style>
</head>

<body>
<header>
  <div class="logo">VAVATEK AI</div>
  <div class="status">● AI NAVIGATION SYSTEM</div>
</header>

<main>
  <h1>Autonomous 3D Navigation</h1>
  <div class="sub">Intelligent drone route planning · 3D environment · Safety validation</div>

  <section class="panel">
    <h3>Configure Navigation</h3>
    <div class="controls">
      <div>
        <label>Environment</label>
        <select id="scene">
          <option value="case_a">Case A</option>
          <option value="case_b">Case B</option>
          <option value="case_c">Case C</option>
        </select>
      </div>
      <div>
        <label>Route Preference</label>
        <select id="preference">
          <option value="shortest">Shortest Route</option>
          <option value="clearance">Greatest Clearance</option>
        </select>
      </div>
      <div>
        <label>Maximum Altitude (metres)</label>
        <input id="altitude" type="number" min="1" placeholder="Scene default">
      </div>
    </div>
    <button id="run" onclick="planRoute()">Run AI Route Planning</button>
    <div id="message">Ready to plan your navigation route.</div>
  </section>

  <section class="panel">
    <h3>Planning Overview</h3>
    <div class="stats">
      <div class="stat"><small>Planning Status</small><h2 id="status">--</h2></div>
      <div class="stat"><small>Valid Routes</small><h2 id="count">--</h2></div>
      <div class="stat"><small>Planning Attempts</small><h2 id="attempts">--</h2></div>
    </div>
  </section>

  <section class="panel">
    <h3>Interactive 3D Environment</h3>
    <div id="scene3d"></div>
    <div class="legend">
      <span><i class="dot" style="background:#60a5fa"></i>Route 1</span>
      <span><i class="dot" style="background:#4ade80"></i>Route 2</span>
      <span><i class="dot" style="background:#facc15"></i>Route 3</span>
      <span><i class="dot" style="background:#ef4444"></i>Obstacles</span>
      <span><i class="dot" style="background:#22c55e"></i>Start</span>
      <span><i class="dot" style="background:#f97316"></i>Goal</span>
    </div>
    <p class="hint">Drag to rotate · Scroll to zoom · Right-click and drag to move the camera.</p>
  </section>

  <section class="panel">
    <h3>Route Analysis</h3>
    <div id="routes">Run AI planning to see route details.</div>
  </section>
</main>

<footer>VAVATEK AI · Autonomous 3D Navigation Planner</footer>

<script type="module">
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

const container = document.getElementById("scene3d");

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x080d19);

const camera = new THREE.PerspectiveCamera(
  50, container.clientWidth / container.clientHeight, 0.1, 2000
);
camera.position.set(18, 16, 22);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(container.clientWidth, container.clientHeight);
renderer.shadowMap.enabled = true;
container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.target.set(5, 3, 5);

scene.add(new THREE.AmbientLight(0xffffff, 1.2));

const light = new THREE.DirectionalLight(0xffffff, 2);
light.position.set(10, 20, 10);
scene.add(light);

let worldGroup = new THREE.Group();
scene.add(worldGroup);

function material(color, opacity = 1) {
  return new THREE.MeshStandardMaterial({
    color, roughness: 0.65,
    transparent: opacity < 1,
    opacity
  });
}

function addMarker(position, color, radius = 0.35) {
  const marker = new THREE.Mesh(
    new THREE.SphereGeometry(radius, 24, 24),
    material(color)
  );
  marker.position.set(...position);
  worldGroup.add(marker);
}

function addLabel(text, position, color) {
  const canvas = document.createElement("canvas");
  canvas.width = 256;
  canvas.height = 64;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = color;
  ctx.font = "bold 32px Arial";
  ctx.fillText(text, 10, 42);

  const texture = new THREE.CanvasTexture(canvas);
  const sprite = new THREE.Sprite(
    new THREE.SpriteMaterial({ map: texture, transparent: true })
  );
  sprite.position.set(position[0], position[1] + 0.8, position[2]);
  sprite.scale.set(2.5, 0.65, 1);
  worldGroup.add(sprite);
}

function drawWorld(data) {
  scene.remove(worldGroup);
  worldGroup = new THREE.Group();
  scene.add(worldGroup);

  const min = data.bounds.min;
  const max = data.bounds.max;

  const sx = max[0] - min[0];
  const sy = max[1] - min[1];
  const sz = max[2] - min[2];

  const cx = (min[0] + max[0]) / 2;
  const cy = (min[1] + max[1]) / 2;
  const cz = (min[2] + max[2]) / 2;

  const floor = new THREE.Mesh(
    new THREE.BoxGeometry(sx, 0.08, sz),
    material(0x17243a)
  );
  floor.position.set(cx, min[1] - 0.05, cz);
  worldGroup.add(floor);

  const grid = new THREE.GridHelper(
    Math.max(sx, sz), Math.max(2, Math.round(Math.max(sx, sz))),
    0x476080, 0x263650
  );
  grid.position.set(cx, min[1], cz);
  worldGroup.add(grid);

  // Environment boundary
  const boundary = new THREE.Box3(
    new THREE.Vector3(...min),
    new THREE.Vector3(...max)
  );
  const boundaryHelper = new THREE.Box3Helper(boundary, 0x35516f);
  worldGroup.add(boundaryHelper);

  // Obstacles
  (data.obstacles || []).forEach(o => {
    const w = o.max[0] - o.min[0];
    const h = o.max[1] - o.min[1];
    const d = o.max[2] - o.min[2];

    const mesh = new THREE.Mesh(
      new THREE.BoxGeometry(w, h, d),
      material(0xef4444, 0.8)
    );
    mesh.position.set(
      (o.min[0] + o.max[0]) / 2,
      (o.min[1] + o.max[1]) / 2,
      (o.min[2] + o.max[2]) / 2
    );
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    worldGroup.add(mesh);

    const edges = new THREE.LineSegments(
      new THREE.EdgesGeometry(mesh.geometry),
      new THREE.LineBasicMaterial({ color: 0xffaaaa })
    );
    edges.position.copy(mesh.position);
    worldGroup.add(edges);
  });

  // Routes
  const colors = [0x60a5fa, 0x4ade80, 0xfacc15];

  (data.routes || []).forEach((route, index) => {
    const points = route.waypoints.map(
      p => new THREE.Vector3(p[0], p[1], p[2])
    );

    if (points.length < 2) return;

    const geometry = new THREE.BufferGeometry().setFromPoints(points);
    const line = new THREE.Line(
      geometry,
      new THREE.LineBasicMaterial({
        color: colors[index % colors.length],
        linewidth: 3
      })
    );
    worldGroup.add(line);

    points.forEach(p => {
      const sphere = new THREE.Mesh(
        new THREE.SphereGeometry(0.09, 10, 10),
        material(colors[index % colors.length])
      );
      sphere.position.copy(p);
      worldGroup.add(sphere);
    });
  });

  if (data.start) {
    addMarker(data.start, 0x22c55e);
    addLabel("START", data.start, "#4ade80");
  }

  if (data.goal) {
    addMarker(data.goal, 0xf97316);
    addLabel("GOAL", data.goal, "#fb923c");
  }

  controls.target.set(cx, cy, cz);
  const maxDim = Math.max(sx, sy, sz, 5);
  camera.position.set(
    cx + maxDim * 1.6,
    cy + maxDim * 1.2,
    cz + maxDim * 1.8
  );
  camera.near = 0.1;
  camera.far = maxDim * 30;
  camera.updateProjectionMatrix();
  controls.update();
}

function animate() {
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}
animate();

window.addEventListener("resize", () => {
  const w = container.clientWidth;
  const h = container.clientHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
});

window.planRoute = async function() {
  const button = document.getElementById("run");
  const message = document.getElementById("message");

  button.disabled = true;
  message.textContent = "AI agent is planning routes. Please wait...";

  try {
    const preference = document.getElementById("preference").value;
    const altitude = document.getElementById("altitude").value;

    const response = await fetch("/api/plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        scene: document.getElementById("scene").value,
        preference,
        altitude
      })
    });

    const data = await response.json();

    if (!response.ok) throw new Error(data.error || "Planning failed");

    document.getElementById("status").textContent = data.status;
    document.getElementById("count").textContent = data.routes.length;
    document.getElementById("attempts").textContent = data.attempts;
    message.textContent = data.explanation;

    document.getElementById("routes").innerHTML = data.routes.length
      ? data.routes.map((r, i) => `
        <div class="route">
          <b>Route ${i + 1}</b>
          <p>Length: ${Number(r.length_m).toFixed(2)} m<br>
          Minimum clearance: ${Number(r.min_clearance_m).toFixed(2)} m<br>
          Waypoints: ${r.waypoints.map(p => p.join(", ")).join(" → ")}</p>
        </div>
      `).join("")
      : "No valid route found for this environment.";

    drawWorld(data);

  } catch (error) {
    message.textContent = "Error: " + error.message;
  } finally {
    button.disabled = false;
  }
};

// Show the first environment when the page loads
try {
  const response = await fetch("/api/plan", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      scene: "case_a",
      preference: "shortest",
      altitude: ""
    })
  });
  if (response.ok) {
    const data = await response.json();
    drawWorld(data);
  }
} catch (error) {
  console.log("Initial environment preview unavailable:", error);
}
</script>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/api/plan", methods=["POST"])
def plan():
    try:
        data = request.get_json(silent=True) or {}
        scene_id = data.get("scene", "case_a")

        if scene_id not in ("case_a", "case_b", "case_c"):
            return jsonify({"error": "Invalid scene selected"}), 400

        with open(f"datasets/{scene_id}.json", "r", encoding="utf-8") as file:
            scene = json.load(file)

        preference = data.get("preference", "shortest")
        altitude = data.get("altitude")

        if preference == "clearance":
            user_request = "Find the route with greatest clearance"
        else:
            user_request = "Find the shortest safe route"

        if altitude:
            user_request += f" with maximum altitude {altitude}m"

        llm = LLMClient()
        agent = PlannerAgent(llm_client=llm)
        routes = agent.plan_routes(scene, request=user_request)

        if len(routes) == 3:
            status = "ok"
            explanation = "Found 3 valid routes."
        elif len(routes) == 0:
            status = "infeasible" if scene_id == "case_c" else "not_found"
            explanation = "No valid route was found."
        else:
            status = "partial"
            explanation = f"Found {len(routes)} valid routes."

        return jsonify({
            "status": status,
            "explanation": explanation,
            "attempts": agent.last_attempts,
            "routes": routes,
            "bounds": scene["bounds"],
            "obstacles": scene["obstacles"],
            "start": scene["start"],
            "goal": scene["goal"]
        })

    except Exception as error:
        app.logger.exception("Navigation planning failed")
        return jsonify({"error": str(error)}), 500


if __name__ == "__main__":
    app.run(debug=False)
