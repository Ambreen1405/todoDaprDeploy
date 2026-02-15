# Dapr Rollback Procedures

This document outlines the procedures to rollback Dapr integration if needed.

## Rollback Scenarios

### When to Rollback
- Critical performance degradation (>2x slower response times)
- High error rates in Dapr components
- Security vulnerabilities in Dapr runtime
- Unrecoverable issues with Dapr components
- Business requirements change to remove Dapr

### Rollback Approaches
1. **Disable Dapr annotations** (Quick rollback)
2. **Complete removal** (Full rollback)

## Quick Rollback (Disable Dapr)

### Steps
1. **Update Helm values to disable Dapr**:
   ```bash
   helm upgrade todo-app ./helm/todo-chart --set dapr.enabled=false
   ```

2. **Verify pods return to 1/1 Ready state**:
   ```bash
   kubectl get pods
   # Should show 1/1 Ready instead of 2/2 Ready
   ```

3. **Verify application functionality**:
   ```bash
   # Test that the application still works without Dapr
   curl http://<frontend-service>/api/health
   ```

4. **Monitor application logs** for any issues

### What Gets Rolled Back
- Dapr sidecars are removed from pods
- Dapr annotations are removed from deployments
- Application reverts to direct service communication
- State management falls back to application's original implementation
- Pub/sub functionality is disabled

### What Remains
- Dapr components (statestore, pubsub) stay deployed
- Dapr configuration remains
- Application code changes remain (but Dapr calls become no-ops)

## Complete Rollback (Full Removal)

### Pre-Rollback Checks
1. Verify current system state
2. Backup current configuration
3. Communicate downtime window if needed
4. Prepare rollback scripts

### Steps

1. **Backup current state**:
   ```bash
   # Export current configuration
   kubectl get all -o yaml > backup-pre-rollback.yaml
   
   # Export Dapr components
   kubectl get components -o yaml > dapr-components-backup.yaml
   ```

2. **Update application code to remove Dapr dependencies**:
   - Remove Dapr event publishing calls
   - Remove Dapr state management calls
   - Revert to direct service communication
   - Remove Dapr imports and dependencies

3. **Deploy application without Dapr integration**:
   ```bash
   # Deploy updated application
   kubectl apply -f updated-application-manifests.yaml
   ```

4. **Remove Dapr components**:
   ```bash
   # Remove Dapr components
   kubectl delete component statestore pubsub
   
   # Remove Dapr configuration
   kubectl delete configuration appconfig
   ```

5. **Uninstall Dapr (if no other applications use it)**:
   ```bash
   dapr uninstall -k
   ```

6. **Verify complete rollback**:
   ```bash
   # Verify no Dapr components exist
   kubectl get components
   
   # Verify no Dapr annotations on pods
   kubectl get pods -o yaml | grep dapr
   
   # Test application functionality
   curl http://<frontend-service>/api/health
   ```

## Rollback Verification

### Post-Rollback Checks
1. **Application functionality**:
   - All API endpoints work
   - User authentication works
   - Task operations work
   - Chat functionality works (without Dapr state management)

2. **Performance**:
   - Response times return to baseline
   - No performance degradation
   - Resource usage returns to pre-Dapr levels

3. **System stability**:
   - No error logs in application
   - No restarts or crashes
   - All services reachable

### Rollback Success Criteria
- [ ] Application pods show 1/1 Ready status
- [ ] All API endpoints return expected responses
- [ ] No Dapr-related logs in application
- [ ] Response times similar to pre-Dapr baseline
- [ ] No Dapr components in Kubernetes
- [ ] No Dapr annotations on deployments

## Rollback Risks

### Potential Issues
- Data loss in Dapr state store (temporary data only)
- Incomplete removal of Dapr components
- Application dependencies on Dapr functionality
- Configuration drift during rollback

### Mitigation Strategies
- Backup configuration before rollback
- Test rollback procedure in staging environment
- Have support team ready for issues
- Monitor application closely post-rollback

## Rollback Timeline

### Quick Rollback (Disable Dapr)
- Preparation: 5 minutes
- Execution: 10 minutes
- Verification: 15 minutes
- Total: ~30 minutes

### Complete Rollback
- Preparation: 30 minutes
- Execution: 45 minutes
- Verification: 30 minutes
- Total: ~105 minutes

## Rollback Team Responsibilities

### Operations Team
- Execute Kubernetes commands
- Monitor system health
- Verify rollback success

### Development Team
- Provide application-specific verification
- Address code-level issues
- Assist with functionality testing

### SRE Team
- Monitor performance metrics
- Verify system stability
- Handle any infrastructure issues

## Communication Plan

### During Rollback
- Notify stakeholders of rollback initiation
- Provide regular status updates
- Communicate any delays or issues
- Announce rollback completion

### Post-Rollback
- Confirm system stability
- Share verification results
- Document lessons learned
- Plan for future Dapr reintroduction if needed