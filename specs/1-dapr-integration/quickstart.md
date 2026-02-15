# Dapr Integration Quickstart Guide

This guide will help you deploy and verify the Dapr-enabled Todo application.

## Prerequisites

- Kubernetes cluster with Dapr installed (`dapr init -k`)
- Helm 3.x
- kubectl
- Redis instance (either deployed via Helm or external)

## Deployment Steps

### 1. Clone the repository
```bash
git clone <repository-url>
cd todo-web-app
```

### 2. Deploy Redis (if not already available)
```bash
helm repo add bitnami https://charts.bitnami.com/bitnami
helm install redis bitnami/redis --set auth.password=your-redis-password
```

### 3. Create Kubernetes Secret for Redis
```bash
kubectl create secret generic redis-secret --from-literal=password=your-redis-password
```

### 4. Install the Todo Application with Dapr
```bash
cd helm/todo-chart
helm install todo-app . --set dapr.enabled=true
```

### 5. Verify the deployment
```bash
# Check if pods are running with 2/2 containers (app + daprd)
kubectl get pods

# Verify Dapr applications
dapr list -k

# Verify Dapr components
kubectl get components

# Check application logs
kubectl logs <pod-name> -c daprd
```

## Verification Steps

### 1. Check Dapr Sidecars
```bash
kubectl get pods
# You should see pods with 2/2 containers
```

### 2. Verify Dapr Applications
```bash
dapr list -k
# You should see frontend-app and backend-app
```

### 3. Test Service Invocation
```bash
# Forward the frontend port
kubectl port-forward svc/<frontend-service> 3000:3000

# Access the application and verify it works
curl http://localhost:3000/api/health
```

### 4. Check Dapr Components
```bash
kubectl get components
# You should see statestore and pubsub components
```

### 5. Verify Event Publishing/Consumption
- Create a task through the API
- Check backend logs for "Dapr event published successfully" messages
- Check event handler endpoints for received events

### 6. Verify State Management
- Interact with the chatbot
- Check that conversation state is maintained across requests
- Verify state expires after TTL

## Troubleshooting

### Common Issues

1. **Pods stuck at 1/2 Ready**: Dapr sidecar failed to start
   - Check Dapr control plane status: `dapr status -k`
   - Check pod events: `kubectl describe pod <pod-name>`
   - Check Dapr operator logs: `kubectl logs -l app=dapr-operator -n dapr-system`

2. **Redis connection errors**: 
   - Verify Redis is running: `kubectl get pods | grep redis`
   - Verify Redis secret exists: `kubectl get secret redis-secret`
   - Check component status: `kubectl describe component statestore`

3. **Service invocation not working**:
   - Verify app IDs match in deployment annotations and invocation URLs
   - Check Dapr sidecar logs for invocation errors

### Useful Commands

```bash
# Check Dapr control plane
dapr status -k

# List Dapr applications
dapr list -k

# Get Dapr logs for a pod
kubectl logs <pod-name> -c daprd

# Check Dapr components
kubectl get components

# Describe a Dapr component
kubectl describe component <component-name>

# Test service invocation from within a pod
kubectl exec <pod-name> -c <app-container> -- curl http://localhost:3500/v1.0/invoke/<target-app-id>/method/<endpoint>
```

## Rollback Procedure

To disable Dapr and rollback to the original configuration:

```bash
helm upgrade todo-app . --set dapr.enabled=false
```

This will remove Dapr annotations and sidecars while preserving all application functionality.