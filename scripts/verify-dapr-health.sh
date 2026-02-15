#!/bin/bash
# Dapr Health Verification Script
# Verifies the health and status of Dapr components in the Kubernetes cluster

echo "🔍 Dapr Health Verification Script"
echo "=================================="

echo ""
echo "📋 Checking Dapr Control Plane Status..."
dapr status -k

echo ""
echo "📋 Getting Dapr Applications..."
dapr list -k

echo ""
echo "📋 Checking Dapr Components..."
kubectl get components -n default

echo ""
echo "📋 Checking Pod Status (Looking for 2/2 Ready)..."
kubectl get pods -n default

echo ""
echo "📋 Checking Dapr Sidecar Logs for Errors..."
for pod in $(kubectl get pods -n default -o jsonpath='{.items[*].metadata.name}'); do
    if kubectl logs "$pod" -n default -c daprd 2>/dev/null; then
        echo ""
        echo "🔍 Dapr logs for $pod:"
        kubectl logs "$pod" -n default -c daprd --tail=20
    fi
done

echo ""
echo "📋 Verifying Dapr Configuration (if exists)..."
kubectl get daprconfiguration -n default

echo ""
echo "✅ Dapr Health Verification Complete!"