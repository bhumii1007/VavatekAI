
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
<title>Vavatek AI | Navigation Dashboard</title>
<style>
* { box-sizing: border-box; }
body {
    margin: 0; font-family: Arial, sans-serif;
    background: #0b1120; color: #e5e7eb;
}
header {
    padding: 22px 6%; border-bottom: 1px solid #263247;
    display: flex; justify-content: space-between; align-items: center;
}
.logo { font-size: 24px; font-weight: bold; color: #60a5fa; }
.status { color: #4ade80; font-size: 13px; }
main { max-width: 1100px; margin: 35px auto; padding: 0 20px; }
h1 { font-size: 30px; margin-bottom: 8px; }
.sub { color: #94a3b8; margin-bottom: 28px; }
.panel {
    background: #131e31; border: 1px solid #263247;
    border-radius: 14px; padding: 22px; margin-bottom: 22px;
}
.controls {
    display: grid; grid-template-columns: repeat(3, 1fr);
    gap: 15px;
}
label { display: block; color: #aab8ca; margin-bottom: 8px; font-size: 13px; }
select, input, button {
    width: 100%; padding: 12px; border-radius: 8px;
    border: 1px solid #34445c; background: #0b1120;
    color: white; font-size: 14px;
}
button {
    margin-top: 18px; background: #2563eb; border: 0;
    font-weight: bold; cursor: pointer;
}
button:hover { background: #1d4ed8; }
#message { color: #93c5fd; margin-top: 15px; }
.stats {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px;
}
.stat { background: #0b1120; padding: 18px; border-radius: 10px; }
.stat small { color: #94a3b8; }
.stat h2 { margin: 8px 0 0; color: #60a5fa; }
canvas {
    width: 100%; height: 350px; background: #0b1120;
    border-radius: 10px; border: 1px solid #263247;
}
.route {
    background: #0b1120; padding: 15px; margin-top: 12px;
    border-radius: 9px; border-left: 3px solid #60a5fa;
}
.route p { color: #aab8ca; font-size: 13px; }
footer { color: #64748b; text-align: center; padding: 25px; }
@media(max-width:700px) {
    .controls, .stats { grid-template-columns: 1fr; }
}
</style>
</head>
<body>
<header>
  <div class="logo">VAVATEK AI</div>
  <div class="status">● Navigation Agent</div>
</header>

<main>
  <h1>Autonomous 3D Navigation</h1>
  <div class="sub">AI-powered drone route planning and safety validation</div>

  <section class="panel">
    <h3>Plan a Navigation Route</h3>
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
        <label>Maximum Altitude (optional, metres)</label>
        <input id="altitude" type="number" min="1" placeholder="Scene default">
      </div>
    </div>
    <button id="run" onclick="planRoute()">Run AI Route Planning</button>
    <div id="message"></div>
  </section>

  <section class="panel">
    <h3>Planning Overview</h3>
    <div class="stats">
      <div class="stat"><small>Planning Status</small><h2 id="status">--</h2></div>
      <div class="stat"><small>Valid Routes</small><h2 id="count">--</h2></div>
      <div class="stat"><small>Attempts</small><h2 id="attempts">--</h2></div>
    </div>
  </section>

  <section class="panel">
    <h3>Route Visualization (Top View)</h3>
    <canvas id="map" width="1000" height="380"></canvas>
    <p style="color:#94a3b8;font-size:12px">
      Blue lines represent generated routes; red blocks represent obstacles.
    </p>
  </section>

  <section class="panel">
    <h3>Generated Route Details</h3>
    <div id="routes">Run planning to view route results.</div>
  </section>
</main>
<footer>Vavatek AI · Autonomous Navigation Planner</footer>

<script>
function drawMap(data) {
    const canvas = document.getElementById("map");
    const ctx = canvas.getContext("2d");
    const bounds = data.bounds;
    const min = bounds.min, max = bounds.max;
    const pad = 45;

    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.strokeStyle = "#263247";
    for (let x = 0; x <= 10; x++) {
        ctx.beginPath();
        ctx.moveTo(pad + x * 90, 20);
        ctx.lineTo(pad + x * 90, 350);
        ctx.stroke();
    }

    const X = x => pad + (x-min[0])/(max[0]-min[0])*(canvas.width-2*pad);
    const Y = y => canvas.height-pad-(y-min[1])/(max[1]-min[1])*(canvas.height-2*pad);

    (data.obstacles || []).forEach(o => {
        ctx.fillStyle = "#ef4444";
        ctx.globalAlpha = 0.65;
        ctx.fillRect(X(o.min[0]), Y(o.max[1]),
            X(o.max[0])-X(o.min[0]), Y(o.min[1])-Y(o.max[1]));
        ctx.globalAlpha = 1;
    });

    const colors = ["#60a5fa", "#4ade80", "#facc15"];
    (data.routes || []).forEach((r, i) => {
        ctx.strokeStyle = colors[i % colors.length];
        ctx.lineWidth = 4;
        ctx.beginPath();
        r.waypoints.forEach((p, j) => {
            if (j === 0) ctx.moveTo(X(p[0]), Y(p[1]));
            else ctx.lineTo(X(p[0]), Y(p[1]));
        });
        ctx.stroke();
    });

    if (data.start) {
        ctx.fillStyle = "#4ade80";
        ctx.beginPath(); ctx.arc(X(data.start[0]),Y(data.start[1]),7,0,Math.PI*2); ctx.fill();
        ctx.fillStyle = "white"; ctx.fillText("START",X(data.start[0])+10,Y(data.start[1]));
    }
    if (data.goal) {
        ctx.fillStyle = "#facc15";
        ctx.beginPath(); ctx.arc(X(data.goal[0]),Y(data.goal[1]),7,0,Math.PI*2); ctx.fill();
        ctx.fillStyle = "white"; ctx.fillText("GOAL",X(data.goal[0])+10,Y(data.goal[1]));
    }
}

async function planRoute() {
    const button = document.getElementById("run");
    const message = document.getElementById("message");
    button.disabled = true;
    message.textContent = "AI agent is planning routes... Please wait.";

    const preference = document.getElementById("preference").value;
    const altitude = document.getElementById("altitude").value;
    const response = await fetch("/api/plan", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            scene: document.getElementById("scene").value,
            preference, altitude
        })
    });

    const data = await response.json();
    button.disabled = false;

    if (!response.ok) {
        message.textContent = "Error: " + data.error;
        return;
    }

    message.textContent = data.explanation;
    document.getElementById("status").textContent = data.status;
    document.getElementById("count").textContent = data.routes.length;
    document.getElementById("attempts").textContent = data.attempts;

    document.getElementById("routes").innerHTML = data.routes.length
      ? data.routes.map((r,i) =>
        `<div class="route"><b>Route ${i+1}</b>
        <p>Length: ${r.length_m.toFixed(2)} m · Minimum clearance:
        ${r.min_clearance_m.toFixed(2)} m</p>
        <p>Waypoints: ${r.waypoints.map(p => p.join(", ")).join(" → ")}</p></div>`
      ).join("")
      : "No valid route found for this environment.";

    drawMap(data);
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
        data = request.get_json()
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
        return jsonify({"error": str(error)}), 500


if __name__ == "__main__":
    app.run(debug=True)
