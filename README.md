# Vavatek AI – Autonomous 3D Navigation Agent

## 1. Project Overview

Vavatek AI is an autonomous 3D drone navigation agent designed to find safe routes between a starting point and a destination while avoiding obstacles.

The system uses an LLM to understand natural-language navigation requests and deterministic Python tools for route generation, geometric calculations, route validation, and route selection.

## 2. Key Features

- 3D route generation and obstacle avoidance.
- Segment-based obstacle clearance validation.
- Maximum altitude and travel distance checks.
- Generation of up to three distinct valid routes.
- Shortest-route and maximum-clearance preferences.
- LLM integration using Ollama or an OpenAI-compatible API.
- Session-based scene updates and replanning.
- JSON output files and planning logs.
- Automated tests using Pytest.

## 3. Project Architecture

```text
User Request
     |
     v
Planner Agent
     |
     v
LLM Client
(Understands route preference)
     |
     v
Route Generator
     |
     v
Route Validator
     |
     v
Route Selector
     |
     v
JSON Result + Planning Logs
```

## 4. Project Structure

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
├── tests/
├── datasets/
├── examples/
├── schema/
├── results/
├── logs/
├── run.py
├── main.py
├── requirements.txt
├── .env.example
└── README.md
```

## 5. Technologies Used

- Python
- Ollama
- Llama 3.2 (1B)
- OpenAI-compatible API client
- Pytest
- JSON and JSON Schema
- 3D Geometry and Path Planning

## 6. Requirements

- Python 3.10 or above
- pip
- Ollama (for local LLM execution)

## 7. Installation

Install the required Python packages:

```bash
pip install -r requirements.txt
```

For local LLM execution, install Ollama and download the model:

```bash
ollama pull llama3.2:1b
```

Start Ollama before running the project.

## 8. Configuration

The `.env.example` file contains the LLM configuration template.

```env
LLM_PROVIDER=ollama
LLM_MODEL=llama3.2:1b
LLM_BASE_URL=http://localhost:11434/v1
OPENAI_API_KEY=
```

For local execution, use Ollama.

For OpenAI-compatible execution, configure the provider, model, base URL, and API key using environment variables.

Never upload API keys to GitHub.

## 9. Running the Project

Run Case A:

```bash
python run.py --scene datasets/case_a.json --request "Find the shortest safe route" --out results/result_A.json
```

Run Case B:

```bash
python run.py --scene datasets/case_b.json --request "Find the shortest safe route" --out results/result_B.json
```

Find the route with greatest clearance:

```bash
python run.py --scene datasets/case_b.json --request "Find the route with greatest clearance" --out results/result_B_clearance.json
```

Run Case C:

```bash
python run.py --scene datasets/case_c.json --request "Find a safe route" --out results/result_C.json
```

## 10. Session-Based Replanning

The project supports saving scene state using the `--session` argument.

Example:

```bash
python run.py --scene datasets/case_a.json --request "Find the shortest safe route" --out results/result_A.json --session session.json
```

Update obstacles and altitude:

```bash
python run.py --scene datasets/case_a.json --request "Use case B obstacles and limit altitude to 4 m" --out results/result_B.json --session session.json
```

Change route preference:

```bash
python run.py --scene datasets/case_a.json --request "Now find the route with greatest clearance among feasible routes" --out results/result_B_clearance.json --session session.json
```

The session file preserves the updated scene constraints between these requests.

## 11. Automated Testing

Run the complete test suite:

```bash
python -m pytest -v
```

The test suite covers:

- LLM mock response handling.
- Invalid and malformed LLM responses.
- Invalid route rejection.
- Simulated tool failure.
- 3D obstacle distance calculation.
- Case A and Case B route generation.
- Case C infeasibility detection.
- Malformed scene input.
- Missing required scene fields.
- JSON result schema validation.

**Latest test result:** 12 tests passed.

## 12. Output Files

The generated results are stored in the `results/` directory.

| File | Description |
|---|---|
| `result_A.json` | Case A route results |
| `result_B.json` | Case B route results |
| `result_B_clearance.json` | Case B maximum-clearance results |
| `result_C.json` | Case C infeasibility result |

Planning events are recorded in `logs/planning.log`.

## 13. Assumptions and Limitations

- The navigation environment is represented using 3D coordinates and axis-aligned obstacle boxes.
- Route generation and validation are performed using deterministic Python code.
- The LLM currently interprets the route preference, while geometric calculations remain deterministic.
- The route generator uses a coordinate-based graph search.
- The current implementation does not yet provide a complete 12-attempt retry and recovery workflow.
- Dynamic obstacles and real-time drone sensor integration are outside the current implementation.

## 14. Expected Result

The system returns a structured JSON response containing the scene ID, request, planning status, applied constraints, selected routes, route metrics, recommendation, and explanation.

Possible planning statuses include:

- `ok` – Three valid routes found.
- `partial` – One or two valid routes found.
- `infeasible` – A proven obstruction prevents a safe route.
- `not_found` – No route found within the search process.
