# OpsPulse — Containerized IT Monitoring API

[![OpsPulse CI](https://github.com/JasonOgelle/opspulse/actions/workflows/ci.yml/badge.svg)](https://github.com/JasonOgelle/opspulse/actions/workflows/ci.yml)

OpsPulse is a lightweight Python REST-style API developed as a hands-on DevOps portfolio project.

It demonstrates automated testing, Docker containerization, Kubernetes deployment, health monitoring, Git version control, and Continuous Integration (CI) using GitHub Actions.

The application provides health-check endpoints, simulated IT incident records, and incident summaries.

> **Note:** OpsPulse is an educational demonstration. Incident records are simulated and stored in memory. The API is not connected to real production monitoring systems.

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python 3.14 | Application development |
| unittest | Automated unit testing |
| Docker | Containerization |
| Kubernetes | Container orchestration |
| kind | Local Kubernetes cluster |
| Git | Version control |
| GitHub Actions | Continuous Integration |
| Ubuntu / WSL 2 | Linux development environment |

## Application Architecture

In the local `devops-lab` kind cluster, the ClusterIP Service routes each new connection on port `80` to one ready pod on port `8000`. Both pods run the same [Python API](app.py) and keep their own copy of the sample incidents in memory.

```mermaid
flowchart TD
    SRC["OpsPulse source"] -->|"Push or pull request"| CI["GitHub Actions"]
    SRC -->|"Local build"| IMG["opspulse:1.0"]
    CI -->|"6 tests pass"| CHECK(["Build opspulse:ci"])
    IMG -.-> PODS(["2 API pods · port 8000"])
    YAML["k8s/deployment.yaml"] -->|"kubectl apply"| DEP["OpsPulse Deployment"]
    DEP -.->|maintains| PODS
    CLIENT["In-cluster client"] -->|"GET /api/summary"| SVC["opspulse-service:80"]
    SVC --> PODS
    classDef ci stroke:#9081db,stroke-width:2px
    classDef runtime stroke:#229e92,stroke-width:2px
    class CI,CHECK ci
    class SVC,PODS runtime
```

[GitHub Actions](.github/workflows/ci.yml) runs six unit tests and builds `opspulse:ci` on the runner. For the [local deployment](#kubernetes-deployment), you build `opspulse:1.0` and load it into kind.

The [Kubernetes manifest](k8s/deployment.yaml) defines the Deployment and the Service. The Service selects pods labeled `app=opspulse`. Kubernetes checks readiness at `/readyz` and liveness at `/healthz`.

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Application information |
| `/healthz` | GET | Application health status |
| `/readyz` | GET | Application readiness status |
| `/api/incidents` | GET | Simulated incident records |
| `/api/summary` | GET | Incident statistics |

### Example: Health Check

```json
{
  "status": "healthy"
}
```

### Example: Incident Summary

```json
{
  "total_incidents": 3,
  "open_incidents": 1,
  "resolved_incidents": 2
}
```

All incident records are predefined demonstration data.

## Running Locally

### Prerequisites

- Python 3.14
- Git

Clone the repository:

```bash
git clone https://github.com/JasonOgelle/opspulse.git
cd opspulse
```

Start the application:

```bash
python3 app.py
```

By default, the application listens on port 8000.

To use another port:

```bash
PORT=8765 python3 app.py
```

Open:

```text
http://localhost:8765
```

Test the health endpoint:

```bash
curl http://localhost:8765/healthz
```

## Automated Testing

OpsPulse includes six unit tests covering:

1. Homepage response
2. Health endpoint
3. Readiness endpoint
4. Incident retrieval
5. Incident summary
6. Invalid endpoint handling

Run the complete test suite:

```bash
python3 -m unittest discover -v
```

Expected result:

```text
Ran 6 tests

OK
```

## Docker Deployment

Build the Docker image:

```bash
docker build -t opspulse:1.0 .
```

Run the container:

```bash
docker run --rm -d \
  --name opspulse-container \
  -p 127.0.0.1:8766:8000 \
  opspulse:1.0
```

Verify that the container is running:

```bash
docker ps
```

Check application health:

```bash
curl http://localhost:8766/healthz
```

View container logs:

```bash
docker logs opspulse-container
```

Stop the container:

```bash
docker stop opspulse-container
```

The Docker image runs the application as a non-root user.

## Kubernetes Deployment

OpsPulse can be deployed to a local Kubernetes cluster using kind.

### 1. Create a kind cluster

If you do not already have a cluster:

```bash
kind create cluster --name devops-lab
```

Confirm the active Kubernetes context:

```bash
kubectl config current-context
```

Expected:

```text
kind-devops-lab
```

### 2. Load the Docker image

Build the image if necessary:

```bash
docker build -t opspulse:1.0 .
```

Load it into kind:

```bash
kind load docker-image opspulse:1.0 \
  --name devops-lab
```

### 3. Apply the Kubernetes manifest

```bash
kubectl apply -f k8s/deployment.yaml
```

Wait for the Deployment:

```bash
kubectl rollout status deployment/opspulse
```

Verify the application:

```bash
kubectl get deployments
kubectl get pods -l app=opspulse
kubectl get services
```

The Deployment is configured with:

- Two application replicas
- HTTP readiness probes
- HTTP liveness probes
- CPU requests and limits
- Memory requests and limits
- An internal ClusterIP Service

### 4. Access the application

Forward the Kubernetes Service to your laptop:

```bash
kubectl port-forward service/opspulse-service 8767:80
```

Open:

```text
http://localhost:8767
```

Or test:

```bash
curl http://localhost:8767/healthz
```

Press `Ctrl+C` in the port-forward terminal to stop forwarding when finished.

## Continuous Integration

The GitHub Actions workflow is defined in:

```text
.github/workflows/ci.yml
```

It runs automatically on pushes and pull requests.

The workflow:

1. Checks out the repository.
2. Configures Python 3.14.
3. Executes the automated unit tests.
4. Builds the Docker image.

A failed test or failed Docker build causes the workflow to fail.

View workflow results in the repository's **Actions** tab.

## Project Structure

```text
opspulse/
├── .github/
│   └── workflows/
│       └── ci.yml
├── k8s/
│   └── deployment.yaml
├── .dockerignore
├── .gitignore
├── Dockerfile
├── README.md
├── app.py
└── test_app.py
```

## What This Project Demonstrates

- Developing an HTTP API in Python
- Writing and executing automated unit tests
- Building Docker images
- Running containers with non-root users
- Deploying workloads to Kubernetes
- Managing multiple application replicas
- Configuring readiness and liveness probes
- Exposing applications through Kubernetes Services
- Using Git for version control
- Automating tests and image builds with GitHub Actions

## Limitations and Future Improvements

OpsPulse is a demonstration project rather than a production monitoring platform.

Potential improvements include:

- Persistent incident storage
- Dynamic incident creation and management
- Structured application logging
- Prometheus-compatible metrics
- Grafana dashboards
- Integration tests against the running HTTP server
- Container image scanning
- Automated deployment pipelines
- Cloud deployment using infrastructure as code

## Author

Ogelle Jason Onyi Otega

Honours Computer Science undergraduate at Lakehead University.

GitHub: [JasonOgelle](https://github.com/JasonOgelle)
