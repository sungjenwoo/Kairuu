# Kairu — G1 Decision Record (19 Oct 2026)

**Outcome (the Master's words, MD-14):** "Approved with conditions GC-1 through GC-8", dated 19 October 2026. Recorded only after the required records were updated and the final evidence audit (E1–E8) passed.

**Stage 0 is NOT authorized by this Goal 1 decision.** No GitHub setting, repository, software install, commit or PC change has been made.

The live documents are the source of truth: the Readiness Plan (rev 2.1, sections O and P), the Roadmap (rev 2.7), the Staged Implementation Plan (v1.3.8) and the ADR register. The final pre-Stage-0 package (20 Oct 2026) holds the drafts, registers, execution plan and authorization form. The Project copies of the Roadmap (2.2), the Readiness Plan (1.3), the Plan (v1.3.7) and the ADR register are older snapshots.

## Decisions

| ID | Answer |
| --- | --- |
| MD-01 | Approved: Guardian is the sole authority core; monitors are strictly read-only |
| MD-02a | Approved: the exact five layers of Arch §3 plus two cross-cutting planes; nothing renamed |
| MD-02b | Approved: Control Plane = Guardian only; Safety Controller = Guardian authority core; Conductor separate |
| MD-02c | Approved definition B: L0 no model, L1 Reflex, L2 Standard, L3 Deep, L4 multi-agent mission. Separate from A0–A4; never grants permission |
| MD-02d | Kairu v0.2 recorded as unavailable, not as proof that no copy exists |
| MD-03 | Approved: OpenJarvis is an optional local-model engine behind the model gateway |
| MD-04, 08, 09, 11, 12, 13 | Approved (no safety boundary changed; 90% branch coverage is a target only) |
| MD-05 | Architecture v1.1 approved with GC-1, GC-2 |
| MD-06 | Plan v1.3.7 approved with GC-2, GC-3, GC-4, GC-7, GC-8 |
| MD-07a | Risk register accepted as the current documented register |
| MD-07b | R-10, R-17 residual acceptance deferred to the Stage 1b review |
| MD-10 | D24 approved; D25 option 2; D26 by Stage 2.5 |
| MD-15 | Partly answered: D1a = `sungjenwoo/Kairuu` (your message, 19 Oct 2026). Open: account ownership, D1b, D1c (`kairu`, `kairu-claude`), explicit D3, D6, D7 |
| MD-17 (D27, ADR-012) | Proposed; not answered |
| MD-16 | Not authorized |

## Conditions

| ID | Status | Due |
| --- | --- | --- |
| GC-1 | Drafted (P1–P5, P5a, P11); awaiting your approval | Before S0 |
| GC-2 | Partly done; P6–P10 and P12–P14 awaiting approval | Before S0 |
| GC-3 | Satisfied (Plan v1.3.8) | — |
| GC-4 | Satisfied (Plan v1.3.8) | — |
| GC-5 | Approved; not started | Stage 1b acceptance |
| GC-6 | Approved; not started | Stage 1b task list and acceptance |
| GC-7 | Approved; not started | Task lists for Stages 4, 5, 6a, 6b |
| GC-8 | Approved; target confirmed | Stage 0 records; before Stages 7 and 8 |

## Open before Stage 0

- Approve or correct the GC-1 and GC-2 drafts.
- Answer MD-15:
  - Confirmation that `sungjenwoo` is your account and owns `Kairuu` (D1a itself is answered: `Kairuu`).
  - D1b, local copies.
  - D1c, what happens to `kairu` and `kairu-claude`.
  - Explicit D3, D6 and D7.
- Verify plan-dependent GitHub features and costs. Nothing assumes they are available.
- Make `Kairuu` private (RC-01) before anything is pushed to it; it is public today.
- MD-16: separate Stage 0 authorization, with each change RC-01 to RC-11 authorized individually.

Not before Stage 0: BK-1 (before the Stage 1a task list), D18 (before Stage 1b), D26 (by Stage 2.5), R-10/R-17 acceptance (Stage 1b review).
