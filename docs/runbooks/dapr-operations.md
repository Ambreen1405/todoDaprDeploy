# Dapr Operations Runbook

This runbook provides procedures for common operational tasks related to the Dapr-enabled Todo application.

## Table of Contents
1. [Health Checks](#health-checks)
2. [Troubleshooting](#troubleshooting)
3. [Scaling](#scaling)
4. [Monitoring](#monitoring)
5. [Maintenance](#maintenance)

## Health Checks

### Daily Health Check
Run these commands daily to verify system health:

```bash
# 1. Check Dapr control plane
dapr status -k

# 2. Check Dapr applications
dapr list -k

# 3. Check pods (should show 2/2 Ready)
kubectl get pods

# 4. Check Dapr components
kubectl get components

# 5. Run the automated health check script
./scripts/verify-dapr-health.sh
```

### Application-Specific Health Checks
```bash
# 1. Test service invocation
kubectl exec <frontend-pod> -c frontend -- curl -s http://localhost:3500/v1.0/invoke/backend-app/method/health

# 2. Verify state store accessibility
kubectl exec <backend-pod> -c backend -- curl -X POST http://localhost:3500/v1.0/state/statestore \
  -H "Content-Type: application/json" \
  -d '[{"key":"health-test","value":"ok","metadata":{"ttlInSeconds":"60"}}]'

# 3. Verify pub/sub functionality
kubectl exec <backend-pod> -c backend -- curl -X POST http://localhost:3500/v1.0/publish/pubsub/health.test \
  -H "Content-Type: application/json" \
  -d '{"message":"health check"}'
```

## Troubleshooting

### Pods Not Starting (1/2 Ready)
**Symptoms**: Pods show 1/2 Ready status

**Diagnosis**:
```bash
# Check pod events
kubectl describe pod <pod-name>

# Check Dapr sidecar logs
kubectl logs <pod-name> -c daprd

# Check Dapr control plane
dapr status -k
```

**Resolution**:
1. Verify Dapr control plane is running
2. Check if Dapr operator can inject sidecars
3. Verify pod security contexts allow sidecar injection

### Service Invocation Failing
**Symptoms**: Requests between services fail

**Diagnosis**:
```bash
# Check if target app is registered
dapr list -k

# Check Dapr sidecar logs for invocation errors
kubectl logs <calling-pod> -c daprd | grep invoke

# Test invocation manually
kubectl exec <calling-pod> -c <app-container> -- curl -v http://localhost:3500/v1.0/invoke/<target-app-id>/method/<endpoint>
```

**Resolution**:
1. Verify app IDs match between annotations and invocation URLs
2. Check network policies allow pod-to-pod communication
3. Verify Dapr sidecars are running on both services

### State Store Not Working
**Symptoms**: State operations fail or return empty results

**Diagnosis**:
```bash
# Check state store component status
kubectl describe component statestore

# Check Redis connectivity
kubectl logs -l app=redis

# Test state operations manually
kubectl exec <app-pod> -c <app-container> -- curl http://localhost:3500/v1.0/state/statestore/test-key
```

**Resolution**:
1. Verify Redis is running and accessible
2. Check Redis credentials in Kubernetes secret
3. Verify state store component configuration

### Pub/Sub Not Delivering Messages
**Symptoms**: Events published but not received by subscribers

**Diagnosis**:
```bash
# Check pub/sub component status
kubectl describe component pubsub

# Check subscriber endpoint is registered
kubectl logs <subscriber-pod> -c <app-container> | grep -i subscribe

# Check Dapr logs for pub/sub errors
kubectl logs <publisher-pod> -c daprd | grep pubsub
```

**Resolution**:
1. Verify subscription endpoints are correctly registered
2. Check if subscriber service is running and accessible
3. Verify topic names match between publisher and subscriber

## Scaling

### Scaling Applications with Dapr
When scaling applications with Dapr sidecars, consider:

```bash
# Scale deployment
kubectl scale deployment <app-deployment> --replicas=<count>

# Monitor Dapr sidecar resource usage
kubectl top pods --containers

# Adjust Dapr sidecar resource limits if needed
# Update values.yaml and redeploy
```

### Scaling Dapr Control Plane
Monitor Dapr control plane components:

```bash
# Check resource usage of Dapr control plane
kubectl top pods -n dapr-system

# Scale Dapr operator if needed
kubectl scale deployment dapr-operator -n dapr-system --replicas=<count>
```

## Monitoring

### Key Metrics to Monitor
- Dapr sidecar resource usage (CPU, Memory)
- Service invocation success rate and latency
- State store operation success rate and latency
- Pub/sub message delivery rate and latency
- Application response times with/without Dapr

### Setting Up Monitoring
```bash
# Enable Dapr metrics
# Ensure dapr.io/enable-metrics: "true" annotation is set

# Access Dapr metrics
kubectl port-forward <pod-name> 9090:9090
curl http://localhost:9090/metrics
```

### Alerting
Set up alerts for:
- Dapr sidecar crashes or restarts
- High service invocation latency (>100ms)
- State store operation failures
- Pub/sub message delivery failures
- Missing Dapr applications in `dapr list`

## Maintenance

### Updating Dapr Runtime
```bash
# Check current Dapr version
dapr --version

# Update Dapr control plane
dapr upgrade -k

# Restart applications to pick up new sidecar version
kubectl rollout restart deployment/<app-deployment>
```

### Rotating Secrets
```bash
# Update Redis password secret
kubectl create secret generic redis-secret --from-literal=password=<new-password> --dry-run=client -o yaml | kubectl apply -f -

# Restart applications to pick up new secrets
kubectl rollout restart deployment/backend
kubectl rollout restart deployment/frontend
```

### Backup and Recovery
Dapr state store data should be backed up regularly:

```bash
# For Redis state store, use Redis backup mechanisms
kubectl exec -it <redis-master-pod> -- redis-cli BGSAVE
```

### Cleanup
Regular cleanup tasks:

```bash
# Clean up expired state store entries (handled automatically by Redis TTL)
# Monitor Redis disk usage
kubectl exec <redis-master-pod> -- redis-cli INFO memory

# Check for undelivered pub/sub messages
kubectl logs -l app=dapr-placement -n dapr-system
```

## Emergency Procedures

### Dapr Control Plane Down
If Dapr control plane is down:
1. Applications will continue to run but without Dapr capabilities
2. Service invocation will fail
3. State operations will fail
4. Pub/sub will not work

**Immediate Actions**:
- Restart Dapr control plane: `kubectl rollout restart deployment -n dapr-system`
- Monitor application logs for Dapr-related errors
- Consider temporary rollback if critical services are affected

### Data Loss in State Store
If state store data is lost:
1. Applications using state management may lose session data
2. Chat conversations will be reset
3. Cached data will be regenerated

**Recovery**:
- Restore from Redis backups if available
- Applications should handle missing state gracefully
- Users may need to re-authenticate or restart conversations