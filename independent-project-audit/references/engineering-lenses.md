# Engineering lenses

Use these as investigation dimensions, not predetermined defects or mandatory technology choices. First establish the product's actual behavior and justified requirements. Apply only relevant lenses; expand for the domain. For each lens, identify implemented strengths, evidence, limitations and consequences.

## 1. Product and business correctness

Inventory real features, role/platform availability, entry points and lifecycle states. Trace critical workflows end-to-end. Derive invariants from user goals, observed interfaces, schemas and domain constraints; distinguish stakeholder decisions from objectively incorrect behavior. Test creation, changes, approvals, cancellation, historical records, imports/exports, boundary inputs, concurrency, time zones, localization and failure feedback as relevant. Compare equivalent operations across entry points. Verify interactions across features rather than only individual screens. Identify placeholders, unreachable features and partially wired interfaces without assuming they are broken solely because they are unused.

Workforce management example (apply only if relevant): rota creation and publication, recurring and overnight shifts, DST, availability/overlap, qualification checks, open-shift requests, attendance/breaks, geofencing, supervisor/client scope, timesheet corrections, locked pay periods, financial calculations, patrols/check calls and safety escalation. Trace scheduling → attendance → payroll → reporting. Distinguish statutory payroll claims from calculation/export capability.

Other examples: commerce inventory/order/payment/refund reconciliation; messaging membership, ordering and delivery; desktop file editing and crash recovery; developer tools deterministic output, error handling and safe filesystem behavior; ML applications model/data versioning, eval quality, reproducibility and inference cost. Add domain-specific invariants independently.

## 2. Architecture and maintainability

Map actual boundaries, dependency direction, ownership of business rules, sources of truth, module coupling, state models and failure domains. Assess types, validation, error propagation, logging, observability, dependency versions, configuration, portability, build reproducibility and onboarding complexity. Locate actual duplication and divergent behavior; inspect callers before declaring code dead. Review relevant generated code and dependency interfaces without treating vendor code as first-party. Evaluate whether abstractions solve a real problem or increase maintenance burden. Consider AI-assisted technical debt without assuming AI authorship or quality. Recommend changes only when benefits justify regression risk, migration cost and operational complexity.

## 3. Security and privacy

Map authentication, session lifecycles, authorization, tenant/site/resource ownership, roles, identity propagation and trust boundaries. Test positive and negative cases using synthetic users. Review server APIs, direct datastore access, privileged operations, effective policies and function privileges, object storage, subscriptions, admin tooling, external callbacks/webhooks, inputs, uploads, logging, backups, dependency risks and deployment exposure. Verify account suspension, access changes and stale sessions. Check data minimization, retention, sensitive logging and encryption where relevant. Test only isolated authorized targets. Do not expose exploit details beyond what the owner needs for safe remediation; never publish evidence externally. Do not claim legal compliance based on technical controls alone.

## 4. Data and backend

Assess schema, keys, relationships, uniqueness, constraints, state transitions, transactions, locking/concurrency, replay behavior, timestamps, precision, audit history, migrations and effective schema drift. Verify end-to-end consistency and error propagation. Review query predicates, projections, pagination, ordering, batching, N+1, indexes, query plans, pool sizing, storage growth and retention. Use realistic data distribution, including large tenants and long history. Consider caches, consistency and invalidation; determine actual authoritative data. Check whether services are appropriately sized and necessary. For external dependencies, assess contract changes, timeouts, rate limits, fallback and reconciliation.

## 5. Offline and distributed operations

When relevant, trace capture → durable local persistence → replay → acknowledgment → reconciliation → UI feedback. Test intermittent connectivity, application termination, restart, prolonged offline periods, lost responses after server commit, duplicate and out-of-order submissions, conflicting edits, account changes, expired tokens, software upgrades and server recovery. Evaluate ownership and privacy of local data, conflict policy, replay safeguards, ordering dependencies, permanent versus transient failures and operator review. Preserve rejected or uncertain records when business requirements demand it. Separate capture time, received time and approved business time. Do not impose exactly-once transport: evaluate observable business effects and appropriate idempotency. Distinguish real offline mutations from read-only caching. Validate cross-feature effects (e.g. payroll, tracking, notification generation).

## 6. Notifications, jobs and integrations

Trace event creation, persistence, claim, execution, provider acceptance, device delivery and user acknowledgment. Evaluate deduplication, retries/backoff, worker crashes, stale work, cancellation, rate limits, poison messages, scheduling, permissions, batching, ordering and observability. Test with mock or sandbox providers. A successful HTTP response may not prove delivery; inspect the actual provider contract and response. Assess safety-critical escalation separately from ordinary reminders; avoid guaranteeing device delivery. Consider email/SMS/push costs and unnecessary fan-out.

## 7. UI, web, desktop and mobile

Inspect platform entry points, release build configuration, navigation, rendering, data fetching, caching, state consistency, memory, startup, long lists, accessibility, responsiveness, error states, permissions and lifecycle. Measure with representative production builds where possible; development-mode overhead is not production performance. On mobile evaluate background restrictions, offline storage, secure credential storage, network and battery; on desktop evaluate resource lifecycle, local file safety, updates and crash recovery. Test device/OS differences; label emulation limitations. For tracking/sensors, establish when collection starts/stops, accuracy, sampling, privacy, background recovery, permission denial, data minimization and operational needs. Measure rather than infer battery drain from configuration alone.

## 8. Recovery, operations and deployment

Trace failure and recovery for database, filesystem/object store, queues, dependencies, devices, servers and deployments. Inspect executable backup and restore mechanisms, retention, encryption, off-site configuration, consistent recovery points, secrets and permission restoration. Test restoration only into a disposable target, verify contents and functional workflows, record RPO/RTO and conditions. Assess migrations, compatibility of older clients, rollback versus forward recovery, monitoring, alerts, capacity, release gates, reproducibility, incident triage and support burden. Distinguish scripts existing from tested operations. Assess legal/privacy readiness as an engineering gap list, not legal certification.

## 9. Testing and assurance

Inspect test assertions, isolation, data fixtures, test coverage of critical invariants, environment assumptions, disabled/skipped tests, integration boundaries and CI execution gates. Test genuine behavior rather than only mocks; distinguish test existence from execution and passing from comprehensive coverage. Add independent audit-only probes in a disposable environment. Identify missing regression tests for confirmed defects and critical unknowns. Evaluate whether future changes can be validated economically.
