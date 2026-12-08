# Phonebook API — CI/CD with Docker, Kubernetes and PostgreSQL

A containerized Flask REST API deployed to Kubernetes using GitHub Actions for Continuous Integration and Continuous Deployment.

## Project Overview

This project demonstrates an end-to-end DevOps workflow. A Flask Phonebook API is packaged with Docker, tested automatically using GitHub Actions, pushed to Docker Hub, and deployed to a local Kubernetes cluster using a self-hosted GitHub Actions runner.

PostgreSQL provides persistent database storage.

## Architecture

```text
Developer
    |
    v
GitHub Repository
    |
    v
GitHub Actions — CI
    |
    +--> Install dependencies
    +--> Run pytest
    +--> Build Docker image
    +--> Push image to Docker Hub
    |
    v
GitHub Actions — CD
    |
    v
Self-hosted GitHub Actions Runner
    |
    v
Minikube / Kubernetes
    |
    +--> Flask Phonebook API (2+ Pods)
    |
    +--> PostgreSQL Pod
    |       |
    |       v
    |    Persistent Volume Claim
    |
    +--> Kubernetes Service
    +--> ConfigMap and Secret
    +--> Horizontal Pod Autoscaler
    +--> Pod Disruption Budget
```

## Technologies Used

- Python and Flask
- PostgreSQL
- Docker and Docker Hub
- Git and GitHub
- GitHub Actions
- Kubernetes
- Minikube
- kubectl
- Linux / Ubuntu WSL

## Application Features

- Retrieve contacts using GET requests.
- Add contacts using POST requests.
- Store contact information in PostgreSQL.
- Return JSON responses through REST API endpoints.

## CI Pipeline

The GitHub Actions CI workflow:

1. Checks out the source code.
2. Sets up Python.
3. Installs application dependencies.
4. Runs automated tests using pytest.
5. Sets up Docker Buildx.
6. Logs in to Docker Hub.
7. Builds and pushes the Docker image.

Docker images are tagged using the Git commit SHA.

## CD Pipeline

The CD workflow runs after successful completion of the CI workflow.

It:

1. Checks out the successful CI commit.
2. Applies Kubernetes configuration.
3. Updates the Phonebook API image.
4. Deploys the application to Minikube.
5. Checks the deployment rollout.

A self-hosted GitHub Actions runner connects the GitHub workflow to the local Minikube cluster.

## Kubernetes Features

| Feature | Purpose |
|---|---|
| Deployment | Manages application Pods |
| Service | Exposes the Phonebook API inside/outside the cluster |
| ConfigMap | Stores application configuration |
| Secret | Supplies database credentials |
| PostgreSQL | Stores contact records |
| PersistentVolumeClaim | Provides persistent database storage |
| Startup Probe | Checks application startup |
| Readiness Probe | Checks application readiness |
| Liveness Probe | Checks application health |
| Resource Requests and Limits | Controls resource allocation |
| HPA | Automatically scales API Pods |
| Non-root Security Context | Runs the API as user ID 1000 |
| PDB | Helps maintain availability during voluntary disruptions |

## Project Structure

```text
phonebook-ci-cd/
│
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── cd.yml
│
├── k8s/
│   ├── config/
│   │   └── configmap.yaml
│   ├── database/
│   │   ├── postgres-pvc.yaml
│   │   ├── postgres-deployment.yaml
│   │   └── postgres-service.yaml
│   ├── secrets/
│   │   └── secret.yaml
│   ├── deployment.yaml
│   ├── service.yaml
│   └── pdb.yaml
│
├── tests/
│   └── test_app.py
│
├── .dockerignore
├── .gitignore
├── Dockerfile
├── app.py
└── requirements.txt
```

Note: The Kubernetes Secret file is excluded from Git using `.gitignore`. Create the Secret separately in a new cluster.

## Running Locally

### 1. Clone the repository

```bash
git clone https://github.com/masud427/phonebook-ci-cd.git
cd phonebook-ci-cd
```

### 2. Build the Docker image

```bash
docker build -t phonebook-api:v1 .
```

### 3. Start Minikube

```bash
minikube start --driver=docker
```

### 4. Deploy Kubernetes resources

Apply your Secret first, then the ConfigMap, database resources, and application resources.

```bash
kubectl apply -f k8s/secrets/secret.yaml
kubectl apply -f k8s/config/configmap.yaml
kubectl apply -f k8s/database/
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/pdb.yaml
```

The HPA must also be created using its manifest if you have one.

### 5. Check Pods

```bash
kubectl get pods
```

### 6. Access the API

```bash
kubectl port-forward service/phonebook-service 8080:80
```

Open:

http://localhost:8080

## API Testing

### Get contacts

```bash
curl http://localhost:8080/contacts
```

### Add a contact

```bash
curl -X POST http://localhost:8080/contacts \
-H "Content-Type: application/json" \
-d '{"name":"Charlie","number":"12345"}'
```

### Check PostgreSQL directly

```bash
kubectl exec deployment/postgres -- sh -c \
'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT * FROM contacts;"'
```

## Autoscaling Test

The Horizontal Pod Autoscaler was configured with:

- Minimum replicas: 2
- Maximum replicas: 5
- Target CPU utilization: 50%

A temporary load-generator Pod was used to generate requests and demonstrate scaling from 2 to 5 API Pods.

After removing the load generator, CPU usage decreased and Kubernetes began its scale-down process.

## Security

The Flask API container runs as a non-root user:

- User ID: 1000
- Group ID: 1000
- Privilege escalation disabled
- Linux capabilities dropped
- Default seccomp profile enabled

Database credentials are supplied through Kubernetes Secrets rather than hardcoded into the application deployment.

## Database Persistence and Backup

PostgreSQL uses a PersistentVolumeClaim with 1 GiB of storage.

A database backup can be created with:

```bash
kubectl exec deployment/postgres -- sh -c \
'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > phonebook-backup.sql
```

Database persistence was tested by deleting and recreating the PostgreSQL Pod. Existing contacts remained available after the restart.

## What I Learned

- Building containerized Python applications.
- Writing Dockerfiles.
- Automating CI pipelines with GitHub Actions.
- Building and publishing Docker images.
- Deploying applications to Kubernetes.
- Managing application configuration and secrets.
- Connecting Flask applications to PostgreSQL.
- Using PersistentVolumeClaims.
- Configuring health probes and resource limits.
- Implementing horizontal autoscaling.
- Applying container security settings.
- Managing application availability with Pod Disruption Budgets.
- Testing database backups and persistence.

## Author

GitHub: https://github.com/masud427

