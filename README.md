# Vavatek AI – Autonomous 3D Navigation Agent

<p align="center">
  <b>AI-Powered 3D Navigation and Obstacle Avoidance System</b>
</p>

## 🚀 Live Demo

**Website:** https://vavatekai.onrender.com

**GitHub Repository:** https://github.com/bhumii1007/VavatekAI

> Note: The public dashboard is deployed on Render. The current Ollama model runs locally, so online AI route planning requires a remotely configured LLM provider.

## 1. Project Overview

Vavatek AI is an autonomous 3D navigation agent designed to find safe and efficient routes between a starting point and a destination while avoiding obstacles.

The system uses a Large Language Model (LLM) to understand natural-language navigation requests and Python-based tools for route generation, geometric calculations, route validation, and route selection.

It also provides an interactive 3D web dashboard to visualize obstacles, navigation paths, starting points, and destinations.

## 2. Key Features

- Autonomous 3D route planning.
- Intelligent obstacle avoidance.
- Interactive 3D visualization.
- Route rotation, zooming, and scene exploration.
- Shortest-route and maximum-clearance preferences.
- Maximum altitude and distance constraints.
- Generation of up to three valid routes.
- LLM-based natural-language request understanding.
- Session-based scene updates and replanning.
- JSON output and planning logs.
- Automated testing using Pytest.

## 3. Project Architecture

User Request → Planner Agent → LLM Client → Route Generator → Route Validator → Route Selector → JSON Result

The web dashboard communicates with the Flask backend to generate and visualize navigation plans.

## 4. Technologies Used

- Python
- Flask
- Three.js
- Ollama
- Llama 3.2 (1B)
- OpenAI-compatible API
- Pytest
- JSON and JSON Schema
- 3D Geometry and Path Planning
- Git and GitHub
- Render

## 5. Project Structure

```text
VavatekAI/
├── agent/
│   ├── planner.py
│   └── llm_client.py
├── tools/
│   ├── geometry.py
│   ├── validator.py
│   ├── route_generator.py
│   ├── route_selector.py
│   └── scene_loader.py
├── datasets/
├── examples/
├── tests/
├── schema/
├── results/
├── logs/
├── app.py
├── run.py
├── main.py
├── requirements.txt
├── .env.example
└── README.md
```

## 6. Installation

Clone the repository:

```bash
git clone https://github.com/bhumii1007/VavatekAI.git
cd VavatekAI
```

Install dependencies:

```bash
pip install -r requirements.txt
```

For local LLM execution, install Ollama and download the model:

```bash
ollama pull llama3.2:1b
```

Configure the environment using `.env.example`.

## 7. Run the Web Dashboard

Start the Flask application:

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

Select a scene, choose a route preference, and generate a navigation plan.

The 3D dashboard displays obstacles, routes, start and goal positions.

## 8. Run the Navigation Agent

Case A:

```bash
python run.py --scene datasets/case_a.json --request "Find the shortest safe route" --out results/result_A.json
```

Case B:

```bash
python run.py --scene datasets/case_b.json --request "Find the shortest safe route" --out results/result_B.json
```

Maximum clearance:

```bash
python run.py --scene datasets/case_b.json --request "Find the route with greatest clearance" --out results/result_B_clearance.json
```

Case C:

```bash
python run.py --scene datasets/case_c.json --request "Find a safe route" --out results/result_C.json
```

## 9. Session-Based Replanning

The system supports session-based scene updates and navigation replanning using the `--session` argument.

Example:

```bash
python run.py --scene datasets/case_a.json --request "Find the shortest safe route" --out results/result_A.json --session session.json
```

## 10. Automated Testing

Run the test suite:

```bash
python -m pytest -v
```

**Latest test result: 12 tests passed.**

Tests cover:
- LLM response handling.
- Invalid and malformed responses.
- Route validation.
- Geometry and obstacle distance.
- Case A, Case B, and Case C.
- Scene input validation.
- JSON schema validation.

## 11. Deployment

The Flask web application is deployed using Render.

Live URL: https://vavatekai.onrender.com

Source code is maintained on GitHub.

## 12. Future Improvements

- Remote LLM integration for fully online planning.
- Real-time obstacle detection.
- Drone sensor integration.
- Advanced path optimization.
- Dynamic 3D environment updates.
- Improved route-planning algorithms.

---

**Vavatek AI – Autonomous 3D Navigation Agent**