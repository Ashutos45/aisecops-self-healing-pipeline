# 🛡️ Secure Self-Healing AI Model Deployment Pipeline

![License](https://img.shields.io/badge/License-MIT-blue.svg)
![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-green)
![Kubernetes](https://img.shields.io/badge/Kubernetes-1.28%2B-blue)
![Terraform](https://img.shields.io/badge/Terraform-1.5%2B-purple)

An enterprise-grade, highly resilient AI inference platform built from the ground up with **Automated Self-Healing**, **Advanced Adversarial Threat Detection**, and **GitOps-driven Deployment**. Designed to protect Large Language Models (LLMs) and ML endpoints from prompt injections, data extraction, and privilege escalation attacks.

---

## ✨ Key Features

- **🚀 FastAPI Inference Service**: Lightning-fast, async LLM inference utilizing HuggingFace Transformers, with a robust mock fallback for local testing.
- **🧠 Adversarial Detection Engine**: Sophisticated middleware that detects and blocks prompt injections, role overrides, system prompt extraction, and sensitive data extraction.
- **⚡ High-Performance Alerting**: Real-time threat pub/sub alerting powered by Redis Streams.
- **📊 Comprehensive Observability**: Deep insights into latency, attack volume, and request rates via Prometheus & Grafana integrations.
- **🤖 Autonomous Remediation Controller**: A custom Kubernetes Python operator that automatically isolates pods, scales down, or rolls back deployments based on real-time attack velocity.
- **🏗️ Infrastructure as Code**: Declarative provisioning of namespaces and configurations using Terraform.
- **🔒 Zero-Trust Kubernetes Security**: Strict Network Policies enforcing least-privilege zero-trust communication between microservices.

---

## 🏛️ Master Architecture Flow Diagram

Below is the complete end-to-end architecture, encompassing CI/CD pipelines, Kubernetes infrastructure, the request lifecycle, and the autonomous self-healing loop.

```mermaid
graph TD
    %% Styling
    classDef user fill:#3498db,stroke:#2980b9,color:#fff,stroke-width:2px
    classDef git fill:#e67e22,stroke:#d35400,color:#fff,stroke-width:2px
    classDef k8s fill:#326ce5,stroke:#2451ab,color:#fff,stroke-width:2px
    classDef app fill:#2ecc71,stroke:#27ae60,color:#fff,stroke-width:2px
    classDef db fill:#e74c3c,stroke:#c0392b,color:#fff,stroke-width:2px
    classDef monitor fill:#f1c40f,stroke:#f39c12,color:#333,stroke-width:2px
    classDef controller fill:#9b59b6,stroke:#8e44ad,color:#fff,stroke-width:2px
    classDef attacker fill:#e74c3c,stroke:#c0392b,color:#fff,stroke-width:2px,stroke-dasharray: 5 5

    %% CI/CD Flow
    subgraph CI_CD ["🔄 Continuous Integration & Deployment"]
        Code[fa:fa-code Developer Push] -->|Triggers| GitHub[fa:fa-github Actions / CI]
        GitHub --> Lint[Linting & Pytest]
        Lint --> Scan[Trivy & Bandit Scans]
        Scan --> Build[Build Docker Image]
        Build --> Deploy[Terraform + K8s Apply]
    end

    %% Kubernetes Cluster
    subgraph Kubernetes ["☸️ Kubernetes Cluster (Namespace: aisecops)"]
        
        Ingress((fa:fa-network-wired Ingress))
        
        subgraph Services ["Application Layer"]
            FastAPI[fa:fa-server FastAPI Inference Pods]
            Middleware{fa:fa-shield-alt Threat Engine}
            Model((fa:fa-brain ML Model))
        end
        
        subgraph State ["State & Messaging"]
            Redis[(fa:fa-database Redis Streams)]
        end
        
        subgraph Control_Plane ["Self-Healing Layer"]
            Remediation[fa:fa-robot Remediation Controller]
        end
        
        subgraph Observability ["Telemetry & Monitoring"]
            Prometheus[fa:fa-chart-pie Prometheus]
            Grafana[fa:fa-chart-line Grafana Dashboard]
        end
        
        %% Internal Routing
        Ingress --> FastAPI
        FastAPI --> Middleware
        Middleware -->|Safe Request| Model
        Model -->|Prediction| FastAPI
        
        %% Threat Path
        Middleware -.->|Threat Detected >=0.6| Block[fa:fa-ban 403 Forbidden]
        Middleware ==>|Publish Alert| Redis
        FastAPI ==>|Expose Metrics| Prometheus
        
        %% Self-Healing Path
        Redis ==>|Consume Alerts| Remediation
        Remediation -.->|Evaluate Thresholds| Actions{Action Required?}
        Actions -.->|> 10/min| Restart[Isolate/Restart Pod]
        Actions -.->|> 25/min| Rollback[Rollback Deployment]
        Actions -.->|> 50/min| ScaleZero[Scale to Zero]
        
        %% Feedback loop to K8s API
        Restart -.-> FastAPI
        Rollback -.-> FastAPI
        ScaleZero -.-> FastAPI
        
        %% Monitoring Path
        Prometheus ==>|Scrape| Grafana
    end

    %% External Actors
    Developer((fa:fa-user Developer)):::user --> Code
    LegitUser((fa:fa-user Normal User)):::user -->|Safe Prompt| Ingress
    Attacker((fa:fa-user-ninja Attacker)):::attacker -->|Malicious Prompt Injection| Ingress
    
    %% Connections between subgraphs
    Deploy -->|Updates| Kubernetes

    class Code,GitHub,Lint,Scan,Build,Deploy git;
    class Kubernetes,Ingress k8s;
    class FastAPI,Middleware,Model app;
    class Redis db;
    class Prometheus,Grafana monitor;
    class Remediation,Actions,Restart,Rollback,ScaleZero controller;
```

---

## ⚙️ Setup & Installation Instructions

### Prerequisites
- Docker
- Minikube
- Terraform (v1.5+)
- `kubectl`
- Python 3.12+

### 1. Local Development Setup
```bash
# Initialize virtual environment
python -m venv venv
source venv/bin/activate  # On Windows use: .\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run comprehensive test suite
pytest app/tests/ --cov=app

# Start FastAPI server locally with hot-reloading
uvicorn app.main:app --reload
```

### 2. Infrastructure Provisioning (Terraform)
Deploy the foundational Kubernetes namespaces and configurations:
```bash
cd terraform
terraform init
terraform apply -auto-approve
```

### 3. Kubernetes Deployment
Ensure Minikube is running, then apply the microservices architecture:
```bash
cd k8s
kubectl apply -f .
```

### 4. Telemetry & Monitoring Setup
Grafana and Prometheus are deployed automatically. Port-forward to access their UIs:
```bash
# Access Grafana (Default login: admin / admin)
kubectl port-forward svc/grafana 3000:3000 -n aisecops

# Access Prometheus
kubectl port-forward svc/prometheus 9090:9090 -n aisecops
```

### 5. Running the Adversarial Attack Simulator
Test the Threat Engine and Self-Healing capabilities in real-time!
```bash
# 1. Port-forward the inference service
kubectl port-forward svc/inference-service 8000:80 -n aisecops

# 2. In another terminal, run the attack simulator
python attack_simulator.py
```
*Watch as the Remediation Controller automatically detects the spike in attacks and scales down or restarts the compromised pods!*

---

## 📈 Security Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/predict` | Main ML inference endpoint (Protected by Threat Engine) |
| `GET`  | `/security/stats` | View real-time threat scores and attack metrics |
| `GET`  | `/security/attacks` | Review the latest blocked adversarial payloads |
| `GET`  | `/dashboard` | Complete overview of system health and security status |

---
*Built for the future of secure AI deployment.*
