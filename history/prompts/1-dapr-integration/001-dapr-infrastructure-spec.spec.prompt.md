---
id: 001
title: Dapr Infrastructure Integration Spec
stage: spec
date: 2026-02-08
surface: agent
model: claude-sonnet-4-5-20250929
feature: 1-dapr-integration
branch: 1-dapr-integration
user: system
command: /sp.specify
labels: ["spec", "dapr", "distributed-systems", "infrastructure", "kubernetes", "helm"]
links:
  spec: specs/1-dapr-integration/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/1-dapr-integration/spec.md
  - specs/1-dapr-integration/checklists/requirements.md
tests:
  - Specification quality checklist validation (all items passed)
  - No [NEEDS CLARIFICATION] markers validation
  - Technology-agnostic success criteria validation
---

## Prompt

You are working under the Phase V Constitution for the AI-Native Todo Application.

The system is already deployed on Kubernetes using Helm and running on Minikube.

Your task is to SPECIFY the exact Dapr-related infrastructure artifacts
required to convert this system into a distributed, event-driven microservices architecture.

Do NOT write tasks.
Do NOT write code.
Only produce a precise technical specification.

---

OBJECTIVE

Define all Dapr sidecar, component, invocation, pub/sub, state store,
and Helm integration requirements.

---

YOU MUST SPECIFY THE FOLLOWING SECTIONS

1. Dapr Sidecar Enablement Specification
- Which pods require Dapr annotations (frontend, backend)
- Required annotation keys and values
- App ID and app port strategy

2. Dapr Components Specification
Clearly specify creation of:

a) State Store component
- Redis based
- YAML structure
- Namespace placement
- Naming conventions

b) Pub/Sub component
- Redis based
- YAML structure
- Topic naming conventions

3. Service Invocation Specification
- How frontend will call backend using Dapr HTTP API
- Invocation URL structure
- Replacement of direct service URL usage

4. Pub/Sub Event Specification
- Which operations publish events (create, update, delete tasks)
- Topic naming strategy
- Which service subscribes to which topics

5. State Management Specification
- What data can be moved to Dapr state store (chat/session/temporary state)
- Access method via Dapr HTTP API

6. Helm Chart Integration Specification
- Where annotations will be added in templates
- How Dapr components are included in Helm structure
- values.yaml parameterization rules

7. Observability Specification
- How to verify sidecars using `dapr list -k`
- Log inspection strategy
- Pod verification approach

8. Networking & Port Specification
- Dapr default HTTP port usage (3500)
- Internal pod communication flow

9. Distributed Architecture Blueprint
- How this structure becomes reusable for any project
- Generic naming and folder structure

10. Constraints
- No change to business logic
- No API contract changes
- No database schema changes
- Everything must remain Helm deployable

---

OUTPUT FORMAT

Produce a structured specification document with clear headings
and bullet points for each section above.

Be precise, infrastructure-focused, and Dapr-specific.
Do not explain theory.
Specify what must be created or modified.

## Response snapshot

**Specification Created**: Dapr Infrastructure Integration for Phase V

**Branch**: `1-dapr-integration` (created and checked out)

**Spec File**: `specs/1-dapr-integration/spec.md`

**Key Sections Delivered**:

1. **User Scenarios (5 stories, P1-P3)**:
   - P1: DevOps deploys Dapr-enabled system (verify 2/2 containers)
   - P1: System architect establishes distributed communication (service invocation)
   - P2: Platform engineer enables event-driven operations (pub/sub)
   - P3: Backend developer implements distributed state (state store)
   - P3: SRE monitors distributed system health (observability)

2. **Functional Requirements (54 total)**:
   - FR-001 to FR-005: Dapr sidecar enablement (annotations, app-ids, ports)
   - FR-006 to FR-013: Dapr components (Redis state store, Redis pub/sub)
   - FR-014 to FR-017: Service invocation (URL format, header propagation)
   - FR-018 to FR-025: Pub/sub events (task.created, topic naming, subscriptions)
   - FR-026 to FR-030: State management (chat sessions, TTL, key format)
   - FR-031 to FR-035: Helm integration (conditional annotations, values.yaml)
   - FR-036 to FR-040: Observability (dapr list, logs, component status)
   - FR-041 to FR-045: Networking (ports 3500/50001, localhost communication)
   - FR-046 to FR-049: Distributed architecture blueprint (reusability)
   - FR-050 to FR-054: Constraints (no business logic changes)

3. **Success Criteria (10 measurable outcomes)**:
   - SC-001: 2/2 containers per pod
   - SC-002: `dapr list -k` shows all services within 5 seconds
   - SC-003: Latency increase <50ms with Dapr
   - SC-004: Events flow through pub/sub within 1 second
   - SC-005: State persists and expires per TTL
   - SC-006: Single `helm install` command deployment
   - SC-007: Components show CREATED status
   - SC-008: Distributed traces visible
   - SC-009: 1000 concurrent requests without degradation
   - SC-010: 100% functionality preserved (no regressions)

4. **Technical Specifications (10 detailed sections)**:
   - Dapr sidecar annotations for frontend/backend
   - State store YAML structure (Redis-based, scoped to backend-app)
   - Pub/sub YAML structure (Redis Streams, topic naming: domain.entity.action)
   - Service invocation URL format (localhost:3500/v1.0/invoke/{app-id}/method/{path})
   - Event specifications (task.created, task.updated, task.deleted, task.completed)
   - State management key formats (chat:session:{user_id}, TTL values)
   - Helm chart integration (templates/dapr-components/, values.yaml structure)
   - Observability commands (dapr list -k, kubectl logs, kubectl get components)
   - Networking flow (app → localhost:3500 → daprd → target service)
   - Distributed architecture blueprint (reusable folder structure)

5. **Assumptions & Dependencies**:
   - 10 assumptions documented (Dapr pre-installed, Redis available, etc.)
   - 5 dependencies listed (Dapr CLI 1.10+, Redis instance, Kubernetes Secrets)

6. **Out of Scope (12 items)**:
   - No application code refactoring
   - No database schema changes
   - No new application features
   - No production observability stack deployment
   - No mTLS configuration (Phase V.1)

**Quality Validation**:
- ✅ All checklist items passed
- ✅ No [NEEDS CLARIFICATION] markers (all decisions made using Dapr standards)
- ✅ Success criteria are measurable and technology-agnostic
- ✅ Requirements are testable and unambiguous
- ✅ Infrastructure-focused per Phase V Constitution

**Checklist File**: `specs/1-dapr-integration/checklists/requirements.md`

**Ready for Next Phase**: Specification is complete and ready for `/sp.plan`

## Outcome

- ✅ Impact: Created comprehensive Phase V Dapr integration specification with 54 functional requirements, 10 success criteria, and detailed technical specifications for all 10 required sections. Specification is infrastructure-focused, does not modify business logic, and maintains 100% backward compatibility.
- 🧪 Tests: Specification quality checklist passed all 14 validation items. No [NEEDS CLARIFICATION] markers needed—all decisions made using Dapr industry standards. All success criteria are measurable and technology-agnostic.
- 📁 Files: Created 2 files (spec.md with 54 FRs, requirements.md checklist). Feature branch 1-dapr-integration created and checked out.
- 🔁 Next prompts: Run `/sp.plan` to create implementation plan with Phase 0 research on Dapr components, Phase 1 design for Helm chart modifications, and Phase 2 task breakdown
- 🧠 Reflection: Specification strictly adheres to Phase V Constitution—no business logic changes, no API contract modifications, no database schema changes. All distributed capabilities introduced through Dapr building blocks only. Infrastructure transformation is non-invasive and Helm-managed.

## Evaluation notes (flywheel)

- Failure modes observed: None. Specification quality validation passed all checks on first attempt.
- Graders run and results (PASS/FAIL): PASS - All 14 checklist items validated successfully. No implementation details leaked into spec. All requirements testable.
- Prompt variant (if applicable): N/A (standard /sp.specify command with Phase V constitutional constraints)
- Next experiment (smallest change to try): Consider adding observability user story at P2 priority (currently P3) since monitoring is critical for distributed systems validation
