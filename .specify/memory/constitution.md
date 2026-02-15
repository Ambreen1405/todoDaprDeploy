<!-- SYNC IMPACT REPORT
     Version change: 3.0.0 → 4.0.0
     Modified principles: Phase Isolation → Phase V Dapr Focus, Infrastructure-First Intelligence → Dapr-First Integration
     Added sections: Phase V Principles, Dapr-Powered Distributed Architecture, Dapr Integration Standards
     Removed sections: Phase IV-specific infrastructure agents (docker-architect, minikube-deployment)
     Templates requiring updates:
     - .specify/templates/plan-template.md ✅ updated
     - .specify/templates/spec-template.md ✅ updated
     - .specify/templates/tasks-template.md ⚠️ pending review
     - DAPR_AGENTS_SUMMARY.md ✅ created
     Follow-up TODOs: None
-->
# Todo Application Phase V Constitution: Dapr-Powered Distributed Microservices

## Overview
Phase V transforms the existing Kubernetes-deployed AI-Native Todo Application (Frontend + Backend + Neon DB + AI Chatbot) into a Dapr-powered, distributed, event-driven microservices architecture. This phase does NOT modify application business logic but introduces Dapr sidecars, service invocation, pub/sub messaging, and distributed state management to convert the system into a true cloud-native distributed architecture.

## Core Principles

### 1. Phase V Dapr Focus
- Phases II, III, and IV (application logic, APIs, business rules, Kubernetes infrastructure) remain unchanged
- NO modification of database schemas, API contracts, or application features
- NO redesign of existing Kubernetes or Helm infrastructure
- ONLY extend the system using Dapr capabilities (sidecars, components, invocation, pub/sub, state)
- All changes MUST be Kubernetes-native and Helm-managed

### 2. Dapr-First Integration
- All distributed capabilities MUST be introduced through Dapr building blocks
- Everything MUST remain production-grade Kubernetes artifacts
- Dapr sidecars, service invocation, pub/sub, and state store are the sole focus
- All outputs MUST be deployable via Helm install with no manual intervention
- System MUST remain fully functional through the entire transformation

### 3. Service Communication Transformation
- Convert direct API calls to Dapr service invocation
- Convert synchronous task operations to event-driven pub/sub patterns
- Implement distributed state management using Dapr state store
- NO hardcoded service URLs—use Dapr app-id for service discovery
- ALL inter-service communication MUST use Dapr APIs

### 4. Component Management Excellence
- Dapr components (state store, pub/sub) MUST be Helm-managed
- Redis MUST be used for both state store and pub/sub (free, in-cluster)
- Components MUST use Kubernetes Secrets for authentication (never plain text)
- Component scopes MUST restrict access to appropriate services
- NO manual component YAML editing after Helm generation

### 5. Distributed Intelligence Without Rewriting
- Dapr sidecars MUST be enabled using pod annotations only
- Application code MAY add Dapr SDK calls but MUST NOT change business logic
- Frontend and backend MUST communicate through Dapr invocation
- Chatbot and task operations MUST generate pub/sub events
- Chat history and session state MAY migrate to Dapr state store

## Dapr-Powered Distributed Architecture

### Dapr Integration Standards
All Phase V work MUST follow these Dapr principles:
- **dapr-enable-agent**: Adds Dapr sidecar annotations to existing deployments
- **dapr-component-agent**: Creates state store and pub/sub component YAMLs
- **event-pubsub-agent**: Implements event-driven patterns for chatbot/tasks
- **service-invocation-agent**: Converts HTTP calls to Dapr service invocation
- **state-management-agent**: Implements distributed state storage
- **dapr-helm-integration-agent**: Updates Helm charts for Dapr support
- **dapr-observability-agent**: Sets up monitoring and debugging
- **distributed-architecture-agent**: Plans microservices decomposition strategy

### Target Architecture Transformation
**From**: Direct API calls between services
**To**: Dapr service invocation with built-in resilience

**From**: Synchronous task operations
**To**: Event publishing and subscription with pub/sub

**From**: Database-only state
**To**: Dapr-managed distributed state (where appropriate)

**From**: Hardcoded service URLs
**To**: Dapr app-id-based service discovery

### Deployment Architecture
- Dapr sidecars injected into all pods via annotations
- Helm-managed Dapr components (state store, pub/sub)
- Redis for state store and pub/sub messaging
- Kubernetes Secrets for component authentication
- Distributed tracing with Zipkin/Jaeger
- Prometheus metrics for observability

## Distributed Intelligence

### Agent Responsibilities
All Phase V work MUST be performed by specialized Dapr agents:
- **distributed-architecture-agent**: Acts as "Distributed Systems Architect"—analyzes app and designs microservices decomposition
- **dapr-component-agent**: Creates state store and pub/sub component YAMLs (impressive to judges)
- **event-pubsub-agent**: Implements event-driven patterns for task and chatbot operations (impressive to judges)
- **dapr-enable-agent**: Enables Dapr sidecars on existing pods
- **service-invocation-agent**: Converts service calls to Dapr invocation
- **state-management-agent**: Implements distributed state management
- **dapr-helm-integration-agent**: Updates Helm charts for Dapr
- **dapr-observability-agent**: Sets up monitoring and debugging

### Skill-Governed Capabilities
All agents MUST use approved Dapr skills:
- **dapr-component-state-store-skill**: Creates state store component YAMLs
- **dapr-component-pubsub-skill**: Creates pub/sub component YAMLs
- **dapr-pubsub-publish-skill**: Publishes events in application code
- **dapr-pubsub-subscribe-skill**: Subscribes to events in application code
- **event-driven-architecture-skill**: Designs event-driven patterns
- **dapr-sidecar-annotation-skill**: Adds Dapr annotations to deployments
- **dapr-helm-integration-skill**: Integrates Dapr into Helm charts
- **dapr-service-invocation-skill**: Implements service-to-service calls
- **microservice-boundary-analysis-skill**: Defines service boundaries
- **distributed-config-skill**: Manages distributed configuration
- **dapr-state-management-skill**: Implements state operations
- **dapr-observability-skill**: Monitors and debugs Dapr apps
- **dapr-sidecar-config-skill**: Configures Dapr runtime settings

## Dapr Integration Requirements

### Integration Success Criteria
- Each pod runs with a Dapr sidecar (2/2 containers)
- `dapr list -k` shows all services (frontend-app, backend-app, etc.)
- Services communicate through Dapr invocation instead of direct HTTP
- Chatbot and task operations publish events to pub/sub topics
- Redis components power state store and pub/sub
- Helm charts fully manage Dapr integration
- No manual YAML editing required after generation
- System remains fully functional through Helm install

### Service Communication Patterns
**Synchronous (Dapr Service Invocation)**:
- Frontend → Backend API calls
- Chatbot → Task Service (when needed)

**Asynchronous (Dapr Pub/Sub)**:
- Task operations publish `task.created`, `task.updated`, `task.deleted` events
- Chatbot publishes `chat.intent.recognized` events
- Activity Service subscribes to all events for logging
- Analytics subscribes to events for metrics

### Distributed State Management
**Dapr State Store (Redis)**:
- Chat session history (with TTL)
- User session caching (with TTL)
- Temporary workflow state for multi-step chatbot conversations
- Task cache for performance optimization

**PostgreSQL (Unchanged)**:
- Users, Tasks, Activities (primary persistent data)

### Observability Requirements
- Distributed tracing enabled with Zipkin or Jaeger
- Dapr metrics exposed on port 9090
- Prometheus scraping Dapr sidecar metrics
- Correlation IDs propagated across service calls
- Structured logging with Dapr integration

## Hard Constraints

### Absolute Rules (MUST FOLLOW)
1. DO NOT modify business logic of the application
2. DO NOT change database schemas or API contracts
3. DO NOT break existing Kubernetes or Helm setup
4. ONLY extend the system using Dapr capabilities
5. All changes MUST be Kubernetes-native and Helm-managed
6. NO hardcoded secrets or configuration
7. Dapr MUST be enabled using pod annotations only
8. Redis-based components MUST be used for state store and pub/sub
9. The architecture MUST demonstrate service invocation and event-driven communication
10. The system MUST remain fully functional through Helm install

### What This Phase Is About
You are introducing:
- Dapr sidecar containers
- Dapr components (state store and pub/sub)
- Service-to-service communication through Dapr
- Event-driven behavior for chatbot and todo operations
- Distributed state management
- Observability through Dapr tools

### What This Phase Is NOT About
You are NOT:
- Adding new application features
- Modifying business logic or API behavior
- Changing database schemas
- Rewriting the application from scratch
- Introducing new frontend/backend frameworks
- Breaking existing Kubernetes functionality

## Success Criteria

Phase V is considered complete only if:
- Each pod runs with a Dapr sidecar (kubectl shows 2/2 containers)
- `dapr list -k` shows all services with correct app-ids and ports
- Services communicate through Dapr invocation instead of direct HTTP
- Chatbot and task operations generate pub/sub events
- Redis components power state store and pub/sub messaging
- Helm charts fully manage Dapr integration (components, annotations)
- No manual YAML editing is required after Helm generation
- The system behaves like a distributed microservice architecture
- All existing application functionality is preserved
- System remains fully functional through `helm install todo-app ./helm/todo-chart`
- Distributed tracing shows request flows across services
- Dapr metrics are collected and visible in Prometheus

## Decision Priority Order

When ambiguity arises, decisions MUST follow this priority:
1. Phase V Constitution (this document)
2. Existing application architecture (Phases II, III, IV)
3. Dapr best practices and building block patterns
4. Kubernetes and Helm standards
5. Security and distributed systems safety considerations

## Thinking Mode

Always think in this order:
**Kubernetes → Dapr Sidecars → Components → Invocation → Pub/Sub → State → Distributed Blueprint**

Never think in terms of adding new app features.

You are building **Distributed Intelligence** on top of the existing system.

## Constitutional Rule

**Distributed capabilities MUST be introduced through Dapr building blocks using Agents and Skills—no manual infrastructure changes or application rewrites are permitted.**

This ensures the system remains consistent, automated, cloud-native, and aligned with established distributed systems architectural principles while preserving all existing functionality.

**Version**: 4.0.0 | **Ratified**: 2026-02-04 | **Last Amended**: 2026-02-08
