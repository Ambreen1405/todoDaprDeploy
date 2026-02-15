# Dapr Todo Application Deployment Guide

## Prerequisites

Before deploying the Dapr-enabled Todo application, ensure you have the following:

1. **Kubernetes Cluster** (Minikube, Docker Desktop Kubernetes, or other)
2. **Dapr Runtime** installed on the cluster
3. **Helm 3.x**
4. **kubectl**

## Step 1: Install Dapr on Kubernetes

```bash
# Initialize Dapr on the Kubernetes cluster
dapr init -k

# Verify Dapr is running
dapr status -k
```

## Step 2: Prepare the Environment

```bash
# Navigate to the Helm chart directory
cd helm/todo-chart

# Check if Redis is available (required for Dapr state store and pub/sub)
kubectl get pods | grep redis
```

If Redis is not available, install it:

```bash
# Add Bitnami Helm repository
helm repo add bitnami https://charts.bitnami.com/bitnami

# Install Redis
helm install redis bitnami/redis --set auth.password=your-redis-password

# Create Kubernetes secret for Redis password
kubectl create secret generic redis-secret --from-literal=redis-password=your-redis-password
```

## Step 3: Deploy the Application

```bash
# Install the Todo application with Dapr enabled
helm install todo-app . --set dapr.enabled=true

# Wait for pods to be ready (should show 2/2 Ready)
kubectl get pods -w
```

## Step 4: Verify the Deployment

```bash
# Check that Dapr sidecars are injected (pods should show 2/2)
kubectl get pods

# Verify Dapr applications are registered
dapr list -k

# Check Dapr components are deployed
kubectl get components

# Check application logs
kubectl logs -l app=todo-app-backend
kubectl logs -l app=todo-app-frontend

# Check Dapr sidecar logs
kubectl logs -l app=todo-app-backend -c daprd
kubectl logs -l app=todo-app-frontend -c daprd
```

## Step 5: Test the Application

```bash
# Get the frontend service NodePort
kubectl get svc todo-app-frontend

# Access the application (replace with actual NodePort)
# If using Minikube:
minikube service todo-app-frontend --url

# Or port-forward for testing:
kubectl port-forward svc/todo-app-frontend 3000:3000
```

## Expected Results

After successful deployment:

1. **Pods**: Should show 2/2 containers (app + daprd sidecar)
2. **Dapr Apps**: `dapr list -k` should show both frontend-app and backend-app
3. **Components**: Should show statestore and pubsub components
4. **Services**: Both frontend and backend should be accessible
5. **Functionality**: All application features should work as before, but with Dapr capabilities

## Dapr Features Enabled

### 1. Service Invocation
- Frontend communicates with backend via Dapr service invocation
- URL pattern: `http://localhost:3500/v1.0/invoke/backend-app/method/{endpoint}`

### 2. State Management
- Chat session state stored in Dapr state store with TTL
- Task list caching implemented
- User profile caching implemented

### 3. Pub/Sub Events
- Task operations publish events (created, updated, deleted, completed)
- Event subscription endpoints configured
- Events follow CloudEvents 1.0 specification

### 4. Observability
- Distributed tracing enabled
- Metrics collection enabled
- Health checks configured

## Troubleshooting

### Pods not showing 2/2 Ready
```bash
# Check pod events
kubectl describe pod <pod-name>

# Check Dapr sidecar logs
kubectl logs <pod-name> -c daprd

# Verify Dapr control plane
dapr status -k
```

### Service invocation not working
```bash
# Test invocation from within a pod
kubectl exec <frontend-pod> -c frontend -- curl http://localhost:3500/v1.0/invoke/backend-app/method/health
```

### State store not accessible
```bash
# Test state operations
kubectl exec <backend-pod> -c backend -- curl -X POST http://localhost:3500/v1.0/state/statestore \
  -H "Content-Type: application/json" \
  -d '[{"key":"test","value":"hello"}]'
```

### Pub/Sub not working
```bash
# Check component status
kubectl describe component pubsub

# Test publishing
kubectl exec <backend-pod> -c backend -- curl -X POST http://localhost:3500/v1.0/publish/pubsub/test-topic \
  -H "Content-Type: application/json" \
  -d '{"test":"data"}'
```

## Rollback

To disable Dapr without affecting application functionality:

```bash
helm upgrade todo-app . --set dapr.enabled=false
```

This will remove Dapr annotations and sidecars while preserving all application functionality.

## Verification Commands

Run these commands to verify complete functionality:

```bash
# 1. Check all pods are 2/2 Ready
kubectl get pods

# 2. Verify Dapr applications
dapr list -k

# 3. Verify Dapr components
kubectl get components

# 4. Test service invocation
kubectl exec <frontend-pod> -c frontend -- curl -s http://localhost:3500/v1.0/invoke/backend-app/method/health

# 5. Test state store
kubectl exec <backend-pod> -c backend -- curl -s http://localhost:3500/v1.0/state/statestore/test-key || echo "Test key not found (expected on first run)"

# 6. Verify application health
kubectl port-forward svc/todo-app-backend 8000:80
curl http://localhost:8000/health
```