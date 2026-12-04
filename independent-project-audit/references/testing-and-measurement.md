# Testing, failure injection and performance measurement

## Safety preflight (required before execution)

Record exact snapshot, OS/architecture, runtime versions, available CPU/RAM/disk, Docker limits, test tooling and intended test scope. Determine what each command can modify and which services it contacts. Inspect package scripts, hooks, CI commands and test setup/teardown before invoking them. Verify actual resolved destinations, not merely names like `test` or `localhost`. Check database identity, tenant fixtures, storage namespace, environment-variable names (not values), external integrations and egress. Use disposable databases, accounts, containers and stubs. Do not load real credentials into an audit sandbox. Never execute destructive migrations or chaos tests against existing state. If safe isolation cannot be verified, use static inspection and record why runtime checks were blocked.

Do not install packages, pull images or consume paid APIs without relevant permission and an explained need. Prefer installed tools and locked dependencies. Run untrusted code within existing sandbox restrictions; never weaken them. Use resource limits, timeouts, cleanup scoped to audit-created resources, and stop criteria. Never run a production load test as part of this skill.

## Baseline and independent assertions

1. Record build/typecheck/lint/test commands, exit codes, duration, environment, skipped tests and relevant sanitized output. Identify whether test behavior actually exercises the shipped path.
2. Define each independently designed test before execution: invariant, preconditions, synthetic fixture, action, expected observations at each boundary, cleanup, and why the expectation is justified. Use user requirements and independently justified domain/data invariants. Where requirements are ambiguous, state alternatives and do not label a design choice as a defect.
3. Test normal, boundary, forbidden, concurrent, repeated, interrupted and recovered workflows. Check durable state and side effects, not only UI messages or HTTP status. For authorization use multiple synthetic identities with equivalent and differing permissions; confirm both allowed and denied operations. For concurrency use controlled simultaneous operations and inspect final state.
4. For each failure, verify the test itself, actual route/caller, effective configuration, dependent protections and reproducibility. Classify test/environment failure separately from product failure. Include counterevidence and failed attempts to reproduce. Do not modify existing tests to make them pass.

## Suggested controlled experiments (select by architecture)

- Client/server: disconnect before submission, after server commit but before acknowledgment, during download/upload, reconnect and replay; inspect both state and feedback.
- Database: concurrent state transitions, duplicate keys, partial failure, transaction rollback, privilege boundaries, query plans with realistic distributions.
- Background workers: provider timeout/error, duplicate delivery, worker interruption after claim or side effect, delayed retry, cancellation and restart. Use stubs and audit-owned queues.
- Mobile/desktop: app termination/reopen, permissions denied or changed, background/foreground, local persistence, update compatibility. Use real devices only when available; do not infer physical measurements from emulators.
- Recovery: restore backup into disposable target, compare content, permissions, storage and representative workflows. Measure recovery duration and actual data gap. Never overwrite a live or existing development database.

## Performance protocol

For quick audits use bounded probes only; full workload ladders are for relevant deep investigations. Establish a representative workload from discovered product behavior and the user's goals. Define a dataset ladder, tenant/account distribution where applicable, historical depth, payload sizes, workload mix, concurrent active users, arrival rates, burst patterns, duration and success criteria. Differentiate total registered users, active users, connected clients and concurrent in-flight requests. If no usage data exists, label scenarios synthetic assumptions. Include a realistic skewed distribution (e.g. a large tenant) if relevant.

Measure idle → ordinary → peak/burst → sustained → recovery, ramping safely and stopping on resource/error limits. Keep the same build and dataset for comparisons. Warm up, repeat if feasible, record variance, sample sizes and tool overhead. If only one run is possible, label it a single observation. Avoid saturating the user's development machine. Prefer low-overhead instrumentation and bounded queries; use EXPLAIN ANALYZE only on safe isolated workloads because it executes the query.

Capture applicable measurements: wall time, throughput, P50/P95/P99 (with sample sizes), error rates, CPU, peak/steady RAM, disk/IO, network bytes, connection counts, DB query plans, queue depths, synchronization delay, rendering metrics, bundle size, device resource usage and data growth. Report bottleneck evidence, not speculation. Note cache state, instrumentation, environment and whether a release build was used. If a metric is unavailable, mark it unmeasured. Avoid treating synthetic benchmarks as an SLA.

For every benchmark preserve command/script, version, dataset seed, config excluding secrets, parameters, raw sanitized output, summary and limitations. Reproduce the most consequential result before making a capacity claim where feasible.

## Infrastructure and economics (when relevant)

Compare a minimal viable safe deployment, lower-maintenance alternative and growth path. Derive sizing from measured baseline/headroom and workload, not employee counts alone. Separate application, database, storage, egress, backups, notification/payment providers, monitoring, support and incident-response effort. Include redundancy and recovery trade-offs. Verify provider prices from dated sources if available; otherwise clearly label estimates. Show calculations and assumptions, distinguish fixed and variable costs, and do not present estimated capacity on untested hardware as verified. No spending or provisioning without explicit permission. Recommend only changes with meaningful expected benefit and a verification plan.
