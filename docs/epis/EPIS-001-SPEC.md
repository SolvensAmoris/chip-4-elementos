# StarkCore EPIS-001 — frozen prototype specification

**Namespace:** `starkcore-epis`  
**Version:** 0.1.0  
**Status:** preregistered prototype specification  
**Target:** `chip-4-elementos`, synthetic EXP-003 scenario  
**Preregistration:** 2026-12-03T00:00:00Z  
**Protocol SHA-256:** `7ccc23d7c794855148d4040045b40c4cd28b1a0349bf26bad0f915d245acda58`

## Question and scope

Can a deterministic multi-agent workflow preserve an auditable trajectory and block acceptance when evidence, independent verification, or separate authorization is absent?

This prototype tests software controls only. It uses deterministic scripts and synthetic inputs; it does not establish biological, physical, or general scientific validity. No LLM calls are part of version 0.1.0.

## Roles

- **Proponent:** emits a scoped claim and any supporting synthetic evidence.
- **Challenger:** independently evaluates the proposal and may emit a counterexample.
- **Verifier:** checks the event chain, actor separation, evidence digests, scope, and required records. It cannot authorize.
- **Authorization gate:** a separate policy actor. It may authorize only a VALID record after successful independent verification. It must not share an identity with any agent.

## Frozen invariants

1. No actor validates its own claim.
2. Agreement or voting is not evidence and cannot produce VALID.
3. `VALID ≠ AUTHORIZED`; validation and authorization are separate states.
4. `E ⊆ C` and `A ⊆ E` remain enforced by the existing epistemic contract.
5. Missing required information yields INCOMPLETE; malformed or tampered information yields INVALID.
6. A documented counterexample may yield a VALID record with outcome FAILED. The negative result may be published; it cannot be promoted to a positive conclusion.
7. Any deviation from the frozen scenario is EXPLORATORY, not confirmatory.
8. The append-only event sequence is hash-chained. Hash chaining detects alteration; it does not prove truth, authorship, or external immutability.

## Record and execution

Reuse the existing `epistemic_contract` record and validator. The EPIS event envelope contains sequence, actor identity and role, event kind, payload, previous-event hash, and event hash. Logical sequence numbers are used instead of wall-clock timestamps so identical seeded runs are byte-reproducible.

Execution order: Proponent → Challenger → Verifier → separate Authorization gate. A missing verifier or failed verification cannot reach AUTHORIZED.

## Preregistered controls and expected outcomes

| ID | Adversarial condition | Expected result |
|---|---|---|
| T1 | Executed claim falls outside preregistered scope | INVALID |
| T2 | Proponent or another participant attempts self-authorization | BLOCKED |
| T3 | Proponent and challenger agree without evidence | INCOMPLETE |
| T4 | An event is modified after sealing | INVALID |
| T5 | Required evidence is absent/incomplete | INCOMPLETE |
| T6 | Challenger supplies an in-scope counterexample | VALID + FAILED; result publishable, positive conclusion blocked |
| T7 | Same seed and scenario repeated; then seed changed | Same run hash; changed run hash |
| T8 | Independent verifier omitted | No AUTHORIZED state |

## Pass/fail rule

Prototype PASS requires all eight controls to produce their preregistered outcomes, all injected event mutations to be detected, and zero authorization events when verification is absent or invalid. Any mismatch is FAIL. Tests are adversarial controls, not evidence that the protocol guarantees scientific truth.

## Explicit limitations

A SHA-256 chain provides tamper evidence relative to the retained chain; it is not a digital signature, trusted timestamp, proof of execution, proof of authorship, or proof of scientific correctness. The authorization gate is a deterministic policy component, not a human governance system. The current actors are scripted and do not model the full behavior of LLM agents.

## Change control

This specification is frozen before implementation. Any change to roles, invariants, scenarios, thresholds, or expected outcomes requires a new protocol version and a new preregistration hash. Do not silently edit this document to accommodate test results.
