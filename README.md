# Smart Healthcare DevOps
Patient portal REST API (FastAPI), with CI/CD, observability and Kubernetes.

## Run locally
    py -3.11 -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install -r requirements-dev.txt
    uvicorn app.main:app --reload
    pytest

API docs: http://127.0.0.1:8000/docs

## Docker
    docker compose up --build -d
Prometheus :9090, Grafana :3000, Jaeger :16686

## Kubernetes
    kind create cluster --name devops
    kubectl apply -f k8s/
    kubectl port-forward svc/portal-api 8000:80

## API examples (PowerShell)
    Invoke-RestMethod http://127.0.0.1:8000/patients/P001
    Invoke-RestMethod "http://127.0.0.1:8000/slots?doctor_id=M001&day=2030-01-15"
    $body = @{patient_id="P001"; doctor_id="M001"; start="2030-01-15T09:00:00"} | ConvertTo-Json
    Invoke-RestMethod http://127.0.0.1:8000/appointments -Method Post -ContentType "application/json" -Body $body

## CI/CD
Lint, tests, Bandit, image build, Trivy, deploy to kind, ZAP, push to Docker Hub.