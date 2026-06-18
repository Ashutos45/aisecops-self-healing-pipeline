# Secure Self-Healing AI Model Deployment Pipeline

A secure, enterprise-grade AI inference platform with automated self-healing, advanced threat detection, and robust GitOps deployment.

## Features
- **FastAPI Inference Service**: Async, lightweight LLM inference using HuggingFace Transformers with a mock fallback.
- **Adversarial Detection Middleware**: Heuristic-based detection of prompt injection, role override, and system prompt extraction.
- **Redis Alert Stream**: High-performance alerting using Redis Streams.
- **Prometheus & Grafana**: Extensive metrics on latency, attack volume, and request rate.
- **Remediation Controller**: A Kubernetes Python client that automatically scales or rolls back deployments based on attack volume thresholds.
- **Terraform Infrastructure**: declarative provisioning of namespaces and configurations.
- **Security-First Kubernetes**: Network Policies that enforce least-privilege zero-trust communication.

## Architecture

### CI/CD Flow
```mermaid
graph TD
    A[Push to Main] --> B[Lint & Format]
    B --> C[Pytest Unit Tests]
    C --> D[Bandit Security Scan]
    D --> E[Build Docker Image]
    E --> F[Trivy Container Scan]
    F --> G[Push to Registry]
    G --> H[Deploy to Minikube]
```

### Security Boundary Diagram
```mermaid
graph TD
    subgraph Kubernetes Cluster
        subgraph Namespace: aisecops
            I[Ingress / API Gateway]
            F[FastAPI Inference Pods]
            R[Redis Cache Pod]
            P[Prometheus Pod]
            G[Grafana Pod]
            C[Remediation Controller Pod]
        end
    end
    
    User --> I
    I --> F
    F -- Threat Alerts --> R
    F -- Metrics --> P
    C -- Consume Alerts --> R
    C -- Scale/Rollback --> F
    G -- Read Metrics --> P
```

### Self-Healing Workflow
```mermaid
graph TD
    A[Attacker sends Malicious Payload] --> B[FastAPI Middleware Detects Threat]
    B --> C[Block Request 403 & Send Alert to Redis]
    C --> D[Controller Reads Alert Stream]
    D --> E{Check Attack Volume}
    E -- > 10 attacks/min --> F[Isolate Pod Restart]
    E -- > 25 attacks/min --> G[Rollback Deployment]
    E -- > 50 attacks/min --> H[Scale Deployment to 0]
```

## Setup Instructions

### Prerequisites
- Docker
- Minikube
- Terraform
- kubectl
- Python 3.12+

### 1. Local Development
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run tests
pytest app/tests/ --cov=app

# Start FastAPI server locally
uvicorn app.main:app --reload
```

### 2. Terraform Deployment
```bash
cd terraform
terraform init
terraform apply
```

### 3. Kubernetes Deployment
Ensure Minikube is running and Terraform has created the namespace.
```bash
cd k8s
kubectl apply -f .
```

### 4. Monitoring Setup
Grafana and Prometheus are deployed automatically. Port-forward to access them:
```bash
kubectl port-forward svc/grafana 3000:3000 -n aisecops
kubectl port-forward svc/prometheus 9090:9090 -n aisecops
```

### 5. Running the Attack Simulator
Run the simulator to trigger the self-healing mechanisms:
```bash
# First port-forward the inference service
kubectl port-forward svc/inference-service 8000:80 -n aisecops

# In another terminal, run simulator
python attack_simulator.py
```

## Screenshots
_Placeholder for Grafana Dashboard Screenshot_

_Placeholder for Remediation Controller Logs Screenshot_
