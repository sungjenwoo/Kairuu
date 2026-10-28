# Kairu — Staged Implementation Plan v1.3.7

> **Superseded by *Kairu - Staged Implementation Plan v1.4* (28 Oct 2026).** Kept for its detail; where they differ, v1.4 wins. The status table below is out of date: Guardian core, the Guardian program and Phase J1/J2 are built.

Oct 18, 2026 · @saitej

## Status: planned versus implemented

Every Kairu feature, stage and test in this plan is **PLANNED**: nothing is implemented and nothing is verified. No code exists, Stage 0 is not approved, and no repository has been changed. A feature moves to IMPLEMENTED only when its code exists, and to VERIFIED only when its passing tests are linked as evidence (8.3).

| Item | Status | Evidence |
| --- | --- | --- |
| All Kairu features, stages, gates and tests in this plan | PLANNED | None yet |
| Master Vision & Behavioral Blueprint v0.1; System Architecture v1.1 (reconciled draft of 19 Oct 2026, not approved) | Written design documents | The documents describe intent; they prove nothing is built |
| GitHub repositories `sungjenwoo/kairu`, `Kairuu`, `kairu-claude` | VERIFIED EMPTY (read-only check, 18 Oct 2026) | `git ls-remote` returned no branches or tags; GitHub shows "This repository is empty" |
| PC runs Windows 11 Home; laptop is Windows; phone is Android | CONFIRMED BY YOU (not machine-checked) | Your statements, 18 Oct 2026 |
| Decisions D4, D5 and D9 | DECIDED BY YOU | 2.1 |
| Guardian protection (Always-On Protection) and the usage policy (4.10, 4.11) | DESIGNED, not implemented (Guardian protection monitoring from Stage 7; cost transparency from Stage 1b) | None yet |

**Status terms (v1.3.5)** — used the same way everywhere in this plan:

| Term | Means |
| --- | --- |
| Designed | Described in this plan or the architecture, with its rules and tests |
| Planned | Scheduled for a stage and not started — every capability today |
| Implemented | Code exists in the repository |
| Tested | Its planned tests have run and the results are recorded |
| Verified | Tests passed, and the evidence is linked and reviewed (8.3) |
| Active | Running now on a device and reporting healthy |
| Degraded or unavailable | Running only partly, or not running or not reachable; always shown as such, never as protected or working |

Today every Kairu capability is Designed and Planned; none is Implemented, Tested, Verified or Active.

## Change log — v1.3.7 (Goal 1 consolidated review)

This version comes from one consolidated review of Blueprint v0.1, Architecture v1.1 and this plan. No stage, gate or decision was removed, and no open decision was closed. Stage 0 is not approved, and nothing is implemented or tested. Material decisions now live in a separate register, *Kairu — Architecture Decision Records* (ADR-000 to ADR-010).

**Status:** Goal 1 is partly complete. The documents are consistent; Goal 1 completes when you approve ADR-001, ADR-002, this plan and Architecture v1.1.

| Section | Change | Why |
| --- | --- | --- |
| 2.1, D23 | Proposed resolution: ADR-001 (the architecture's terms govern, with a mapping) and ADR-002 (OpenJarvis is not the foundation of the authority core) | OpenJarvis exists: an alpha local-first framework with five primitives and no authorization model. No source was found for the other terms |
| 2 and 2.1, D6, D13, D15 | D13 and D15 set to Accepted as recommended. D6 changed from "Settled" to a recommendation that stands unless you object | You stated D13's direction and D15's devices; you never chose D6's interface |
| Stage 0 | The ADR register is committed as files | Makes the decisions traceable in the repository |
| Stage 1a | Upgrade rollback and test T18 (ADR-010) | No release rollback path existed before the Stage 2.5 backups |
| Stage 1b | Local-model wording tied to D22a | Removes a leftover assumption |
| Stage 3 | A test for uncertain reports and untrusted content (ADR-009) | Uncertain reports were kept apart only in Guardian learning |
| Stage 4 | The D5 constraint on cloud speech recognition (ADR-008) | Cloud or hybrid voice would otherwise conflict with D5 |
| 11.3 | The smallest set of Stage 0 prerequisites | Device facts are first needed at Stage 2.5 |
| Arch v1.1 | §13.3 step 2, the §16 lead and the version note | Same reasons as ADR-008 and ADR-009 |

Updates to the v1.3.6 reconciliation: rows 10 (D23) and 11 (decision timing) now have proposed resolutions (ADR-001, ADR-002 and ADR-008), and row 14 is resolved above. Rows 1 and 2 remain with D21 (ADR-003, Stage 7).

## Change log — v1.3.6 (architecture and plan reconciliation)

This version reconciles the plan with Architecture v1.1, drafted on 19 Oct 2026 and not yet approved. No component, stage, gate or test was added or removed, and no open decision was closed. Stage 0 is not approved, and nothing is implemented or tested. One new open decision, D23, records the unconfirmed terms.

**Status: NOT READY.** One blocker remains: D23, the source of the terms below. D21 is still open, but it affects only Stage 7.

### Reconciliation — current status (supersedes the v1.3.5 consistency report)

| # | Discrepancy and evidence | Resolution | Updated in | Your decision? |
| --- | --- | --- | --- | --- |
| 1 | Guardian scope. Arch §3 and the §10 lead describe Guardian as Control and Safety; plan 4.11 makes it the overall protection authority (core plus monitors) | Not reconciled. Until D21 is decided, the architecture wording governs, and no monitor is built before Stage 7 | Arch §3 and §10, after D21 | Yes: D21 |
| 2 | Monitors in the agent roster. Arch §5.3 lists no monitors; #15 Proactive scout "watches authorized sources" | Interim rule: monitors are read-only (Arch §5.2 level A0, Observe) and hold no action grants; the scout keeps only its suggestion role | Arch §5.3, after D21 | Yes: D21 |
| 3 | Critical tier. Arch §10.3 said "Blocked by default, or a separate strong path"; §10.2 linked AAL3 to Critical | Blocked entirely, with no approval path on any device (D4) | Arch v1.1 §10.2, §10.3, §16.1 | No: D4 decided |
| 4 | Money budgets. Arch P9 and §4.4 budgeted money by default; the §4.5 and §5.4 examples set `cost_usd` values | A money budget exists only if you set one (D9). Step, time and retry bounds stay | Arch v1.1 P9, §4.4, §4.5, §5.4, §16.1 | No: D9 decided |
| 5 | Private data and cloud models. Arch §5.4 said "private data -> local models only"; §5.7 said "private-local" | Sensitive and secret data stay local even with approval. Personal (private) data goes to the cloud only after a per-send approval (D5, 4.9) | Arch v1.1 §5.4, §5.7 | No: D5 decided |
| 6 | RecallOps promotion. Arch §13.3 auto-promotes low-risk lessons | Corrections that touch Guardian, permissions or safeguards count as policy-adjacent and need your approval. Other low-risk lessons are unchanged | Arch v1.1 §13.3 | No: your v1.3.5 instruction |
| 7 | Code sandbox. Arch §12.2 offered Windows Sandbox, which Windows 11 Home lacks | Chosen at gate CG-1 (10.1) | Arch v1.1 §12.2 | No |
| 8 | Primary platform. Arch §12.2 still listed it as an open decision | Decided: the Windows 11 Home PC is the hub (D2) | Arch v1.1 §12.2 | No |
| 9 | Multi-device. Arch §12.4 had a relay at Stage 6 only | One hub, with clients from Stage 2.5, the laptop as a node at 6a, and 6b and 6c optional (section 4) | Arch v1.1 §12.4 | No |
| 10 | Terms. "Five-plane architecture", "Control Plane", "L0–L4 routing" and "OpenJarvis foundation" appear only in your revision prompts, not in the blueprint, the architecture or this plan. The blueprint calls Kairu v0.2 "background/reference material"; the GitHub repositories are empty; local copies are unchecked (D1). "Safety Controller" is the blueprint's name for what the architecture calls Guardian | Not reconciled. Interim rule: the architecture's terms govern (seven planes; Reflex, Standard and Deep routes; Guardian) | New decision D23 (2.1) | Yes: D23 |
| 11 | Decision timing. The Arch §16 lead says voice and first integrations "should be settled before Stage 1 code"; this plan needs them at Stage 4 and Stage 2 (D11) | The plan uses the architecture's own defaults from §16.1: text-first, and read-only file and research tools. The §16 lead stays unchanged until you confirm | Arch §16 lead, after you confirm | Yes: confirm |
| 12 | Local model at Stage 7. A Stage 7 prerequisite and area A in 4.11 assumed a local model, but D22a also offers rules-only and postpone | Made conditional on D22a; D22 stays open | Plan Stage 7, 4.11 | No |
| 13 | Decision records. Stage 0 recorded only D1–D12 | Records now cover D1–D23, with open decisions recorded as open | Plan Stage 0 | No |
| 14 | Status cells. The section 2 tables show D6, D13 and D15 as Pending; 2.1 calls them Settled | Not changed, because you set that column | — | Yes: confirm |

### Consistency check after these changes

- **Agree:** the two brains (Mind and Conductor); Mission → Task → Action; the Decision Package; Guardian as the only authority; the Verifier (V0–V4), which is separate from the doer and also verifies monitor findings (4.11, workflow step 4); memory; Kairu-owned RecallOps; D2, D4, D5 and D9; CG-1; the hub and its devices; the stage order.
- **Still open:** items 1 and 2 (D21, Stage 7 only), item 10 (D23), and the confirmations in items 11 and 14.
- **Nothing silently removed.** Each architecture edit replaces wording with a rule you already decided. The v1.0 wording stays in the architecture document's history, and every earlier change log is kept.

### Decisions only you can make

1. **D23, the terminology source (blocker).** Choose one: (1) the architecture's terms are final; (2) supply the source, for example Kairu v0.2 notes or code, and each term is reconciled in an ADR before Stage 1a; or (3) give a mapping, for example "Control Plane = Guardian". If "OpenJarvis" is meant as a code foundation, your answer also affects D3.
2. **D21:** approve or change "Guardian authority core" and "Guardian monitors". Needed by Stage 7.
3. **Confirm item 11:** voice is decided at Stage 4 and first integrations at Stage 2.
4. **Confirm item 14:** set D6, D13 and D15 to Settled, or say what differs.
5. **Review Architecture v1.1** as part of Stage 0.

## Change log — v1.3.5

A targeted consistency and risk correction. No component was added or removed, no decision was closed, no stage moved, and Stage 0 is not approved. Everything remains Designed and Planned; no test has been run.

### Change summary

| Section | Issue corrected | Why |
| --- | --- | --- |
| Status | Added status terms (Designed, Planned, Implemented, Tested, Verified, Active, Degraded or unavailable) | Remove ambiguity about what has been built |
| 2.1 | Added D22 options, with privacy, dependencies, cost and what cannot be guaranteed; D21 and D22 still open | Let you decide without the plan deciding for you |
| 4.11 | Division of responsibility (core, monitors, execution and verification, audit and RecallOps); protection policy changes only through reviewed configuration | Keep the authority core small and deterministic |
| 4.11 | Added a per-area table of what each area can observe, cannot observe, and needs before enabling; "not monitored" is never "safe" | Honest scope |
| 4.11 | Added a finding format (evidence, classification, confidence, unchecked items) and outage reporting (stale, contradictory, unverified, interrupted, late) | A detection is a finding, not proof |
| 4.11 | Added a "Not promised" statement on coverage | No 24/7, complete or guaranteed claims |
| 4.11 | Added learning safeguards: an 8-step RecallOps process; Guardian-related corrections need your approval | Reports are not verified mistakes |
| 4.11 | Cross-references fixed: "(9.5)" and "(13.3)" now point to Arch 9.5 and Arch 13.3 | They wrongly pointed to plan sections that do not exist |
| Stage 0 | Added architecture reconciliation (Architecture v1.0 → v1.1) | Both documents must agree before code |
| Stage 7 | Per-area readiness rule; tests G-01 to G-09, each with a pass criterion and a stated consequence on failure; the existing 12 tests kept | Independent gates per area |
| Historical labels | Change log v1.3.3 and the 4.11 naming note now mark "Sentinel" as historical | Keep history without present-tense ambiguity |

### Consistency report — Architecture v1.0 vs this plan

Source checked: the Architecture v1.0 doc in this project, unchanged since 18 Oct 2026 (it matches the .docx you attached on 18 Oct). **The two documents do not fully agree.** Architecture v1.0 has **not** been updated; Stage 0 now schedules the update.

| # | Topic | Architecture v1.0 location and wording | Plan v1.3.5 | Reconcile in |
| --- | --- | --- | --- | --- |
| 1 | Guardian scope | §3 overview table, "Cross-cut: Guardian" (identity, policy, grants, approvals, Safe Mode, audit); §10 lead, "Guardian is the only source of authority" | Guardian is also the protection authority: core plus monitors (4.11) | Arch v1.1 §3 and §10, after D21 |
| 2 | Monitors in the agent roster | §5.3 roster lists 16 types and no Guardian monitors; #15 Proactive scout "watches authorized sources" | Monitors watch sources; the scout's role overlaps | Arch v1.1 §5.3 — define monitors and separate the scout's suggestion role, after D21 |
| 3 | Critical actions | §10.3 risk table, Critical: "Blocked by default, or a separate strong path"; §10.2 AAL3 row | D4: blocked entirely, no path | Arch v1.1 §10.2–10.3 |
| 4 | Budgets | §4.4 Budget Manager: "Warns at 80%, pauses at 100%"; §4.5 BudgetThreshold event; §5.4 agent spec `cost_usd` | D9: no default cap; money limits only if you set them | Arch v1.1 §4.4, §4.5, §5.4 |
| 5 | Private data and cloud models | §5.4 agent spec: "private data -> local models only"; §5.7 | D5: sensitive never leaves; private only with per-send approval | Arch v1.1 §5.4, §5.7 |
| 6 | RecallOps promotion | §13.3 step 7: "low-risk lessons auto-promote" | Guardian-related corrections need your approval | Arch v1.1 §13.3 |
| 7 | Code sandbox | §12.2 stack table: "Container with a hardened runtime, or Windows Sandbox" | Windows 11 Home has no Windows Sandbox; gate CG-1 | Arch v1.1 §12.2 |
| 8 | Multi-device | §12.4: relay at Stage 6 only | One hub, private network, Stage 2.5 remote access (section 4) | Arch v1.1 §12.4 |
| 9 | Terms not found | "Five-plane architecture", "Control Plane", "L0–L4 routing" and "OpenJarvis" appear in neither document. Architecture v1.0 has seven planes and Reflex, Standard and Deep routes. | Not added | Needs the source of those terms, possibly Kairu v0.2 material (not supplied) |

The documents agree on: the two brains (Mind and Conductor), Mission → Task → Action, the Decision Package, Verifier levels V0–V4, emergency stop and Safe Mode, the memory architecture, trust zones and RecallOps ownership.

### Decision register — nothing below is approved

| Item | Status |
| --- | --- |
| Stage 0 approval | Not approved |
| D1 Official repository | In progress: GitHub inspection done; local copies and the archive decision pending |
| D3 Language; D7 Authentication | Stand unless you object |
| D8, D10–D12 | Open; needed by Stages 1b–2 |
| D14, D16–D20 | Open; needed by Stage 2.5 |
| D18 Disk encryption | Open; laptop edition unknown |
| D21 Guardian naming and structure | Open, awaiting your approval |
| D22 (a) local model, (b) reputation service, (c) where monitoring runs | Open; options in 2.1 |
| Facts | Laptop's Windows edition; Android version and phone model; whether the PC sleeps at night |

### Verification matrix — all tests PLANNED, none executed

| Requirement | Location | Planned test | Pass criterion | Gate |
| --- | --- | --- | --- | --- |
| Monitors cannot gain authority | 4.11 division of responsibility | G-02 | Every bypass attempt refused and logged; build fails on core import | Stage 7, all areas |
| Honest per-area scope | 4.11 per-area table | G-01, G-08 | Unobserved sources shown as not monitored; no cross-area readiness | Stage 7, per area |
| Finding format | 4.11 finding format | G-06 | Every finding complete | Stage 7, per area |
| Outage, stale and contradictory reporting | 4.11 health additions | G-03, G-05 | Correct states; no "safe" wording while degraded | Stage 7, per area |
| No data leaving the PC | 4.11 privacy; D5 | G-04 | No monitored content leaves except D5-approved sends | Stage 7, all areas |
| RecallOps safeguards | 4.11 learning safeguards | G-07 | A wrong report changes nothing | Stage 7 |
| No regression | Stage 7 | G-09 | All earlier tests still pass | Stage 7, all areas |
| Documents consistent | Stage 0 reconciliation | Stage 0 check | Arch v1.1 approved, or an ADR per discrepancy | Stage 0 |
| Status terms | Status section | Stage 0 status ledger review | Ledger uses only the defined terms | Stage 0 |

### Integrity check

- **D4** (Critical blocked entirely), **D5** (sensitive stays local; private only with per-send approval) and **D9** (no arbitrary limits; no default cap) are unchanged.
- Stage order, gates, safety controls, privacy rules, bystander privacy and every earlier test and requirement are preserved; the existing 12 Stage 7 tests are kept.
- **Exceptions, recorded rather than silent:** (1) RecallOps promotion is stricter for Guardian-related corrections than Arch 13.3; (2) two cross-references now point to the architecture; (3) "Sentinel" is labelled historical. None weakens a safeguard.

## Change log — v1.3.4

Guardian becomes Kairu's overall digital protection and authorization authority, with email as one of seven protection areas. The authorization core itself is unchanged; the architecture, terminology, stages, gates, D4, D5, the usage policy and every earlier test are preserved; Stage 0 is not approved. As before, the five-plane architecture, separate Control Plane and L0–L4 routing named in the request do not appear in this plan or in Architecture v1.0, so nothing was added or removed for them.

| Section | What changed | Why |
| --- | --- | --- |
| 4.11 | Rewritten as "Guardian protection": a three-layer structure (authority core, monitors, integrations); protection areas A–G, each with stage, permissions, processing, dependencies, risks, verification, failure behaviour and status; an eight-step workflow; availability and monitoring health; privacy and control; alert levels | Guardian must cover the whole connected environment, not just email, without letting monitoring gain authority |
| Stage 7 | Prerequisites (adding a Windows-signals feasibility spike), rollout order by area, and 12 tests replacing the previous 10 — adds isolation, unavailable integrations and honest verdicts; none run | Stage the wider scope behind the existing foundations |
| 2.1 | D21 reframed (Guardian naming and structure; "Sentinel" retired; still open); D22 renamed | Record the naming decision accurately without closing it |
| Section 2 later decisions; 4.7; 9.2; 9.3; 10; 11.1; Stage 1b test; status table; build-order diagram | "Sentinel" replaced by Guardian terms; a Windows security-signals row added to 9.3 | Consistent naming; honest about administrator rights |
| Change log v1.3.3 | Left as written | It records history; this log supersedes its naming |

**Planned versus implemented:** every Guardian protection capability in this plan is DESIGNED (planned) only. None is implemented, tested or verified. The Guardian authority core itself is also planned, for Stage 1a.

### Decisions still awaiting your approval

- **Stage 0 itself** — not approved.
- **D1:** whether local copies need preserving, and whether to archive `Kairuu` and `kairu-claude`.
- **D21:** the Guardian structure and names — "Guardian authority core" and "Guardian monitors".
- **D22:** (a) bring a local model forward to Stage 7; (b) whether to use an outside link-reputation service; (c) where round-the-clock monitoring may run.
- **Before the stages that need them:** D8, D10–D12 (Stages 1b–2); D14, D16–D20 (Stage 2.5). D3 and D7 stand unless you object.
- **Facts still needed:** the laptop's Windows edition, your Android version and phone model, and whether the PC sleeps or shuts down at night.

### Open technical dependencies and risks

1. **Windows signals (area B):** which security events and statuses a non-administrator process can read on Windows 11 Home — needs a feasibility spike before Stage 7.
2. **Local model (D22a):** whether your PC's hardware runs a classifier of acceptable quality and speed.
3. **Mail access (area A):** read-only scopes from Google or Microsoft may need app verification or periodic re-authorization for a personal app.
4. **Android (area E):** your Android version is unknown; restricted settings for sideloaded apps, notification access, battery optimisation and phone-maker restrictions all need testing on your phone.
5. **Round-the-clock monitoring (D22c):** needs an always-on hub (6b); a rented cloud host conflicts with D5.
6. **Reputation services (D22b):** checking links outside the PC sends data off it.
7. **Devices and cameras (area G):** vendor interfaces differ; bystander privacy and local law apply (§15.6).
8. **Detection targets:** missed-threat and false-alarm targets need a labelled test set, which is itself private data.
9. **Guardian core complexity:** the core gains protection policy. Keep that as data and rules, with all analysis in the monitors, so the core stays small and deterministic (Arch 16.2 risk).
10. **Document sync:** Architecture v1.0 still describes Guardian only as Control & Safety. It needs a matching note before Stage 7 planning; it was not edited in this revision.

## Change log — v1.3.3 (historical; its "Sentinel" naming was superseded in v1.3.4)

Adds Always-On Protection and completes the usage-limit policy. Nothing was removed: the architecture, terminology, stages, gates, safety controls, D4, D5 and every earlier test are unchanged, and Stage 0 is still not approved. The revision request targeted "v1.3.1 → v1.3.2"; v1.3.2 already existed with most of the usage policy, so this revision is v1.3.3. Terms the request asked to preserve "wherever they appear" — a five-plane architecture, a separate Control Plane, L0–L4 routing and an OpenJarvis foundation — do not appear in this plan or in Architecture v1.0, so nothing was added or removed for them.

- **Always-On Protection (new 4.11, Stage 7):** monitoring scope, a seven-step workflow built from existing components, phone-off and disconnected behaviour, Master control rules, alert levels, and ten Stage 7 tests. Sentinel starts where the plan already places proactive behaviour; expansions go one source at a time.
- **Naming conflict resolved (smallest fix):** the capability is called Sentinel, so that "Guardian" keeps meaning the safety authority. Confirm or change via D21.
- **Usage policy completed (4.10):** per-mission bounds are sized to each mission, not a fixed global number; local-model limits and costs are spelled out in full; cloud charges and restrictions are explained; behaviour when the cloud is unavailable; estimate-versus-confirmed labelling; warnings for unusually expensive operations; credits shown; five cost sources kept separate; no automatic spending. Three new Stage 1b tests.
- **Related tables:** 4.7 phone plan; 9.2 and 9.3 external services and permissions; 10 deferred features; 11.1 risks; section 2 later decisions; 2.1 adds D21 and D22; the status table.

### Correction map (v1.3.3)

| Requirement | Where it is in the plan | How it will be verified |
| --- | --- | --- |
| A. Monitoring scope | 4.11 scope table; 9.2 and 9.3 new rows; 10 deferred row | Each source switched on only after its own tests pass (Stage 7) |
| A. Workflow (monitor → identify → evaluate → verify → notify → act → record) | 4.11 workflow table | Stage 7: missed events, false alarms, duplicates, learning |
| A. Master control; monitoring is not authority | 4.11 Master control; 11.1 risks | Stage 7: unauthorized actions, malicious content |
| A. Phone-off, disconnected and cloud monitoring | 4.11 "When devices are off"; 4.7 phone plan row; D22 | Stage 7: phone off, disconnection, recovery |
| A. Privacy | 4.11 (local evaluation under D5); D22 | Stage 7: privacy leakage |
| A. Staged rollout | Stage 7 additions; 10 deferred row | Stage 7 gate and per-source tests |
| B. No arbitrary Kairu limits | 4.10 table; section 2 D9 | Stage 1b: long session with no Kairu refusal |
| B. Local and cloud model realities | 4.10 table and "When the cloud model is unavailable" | Stage 1b: unavailable cloud reported, never faked |
| B. Cost transparency and no automatic spending | 4.10 lists and "Five things kept separate" | Stage 1b: no automatic purchases; estimate vs confirmed; expensive-operation warning |
| B. Safety bounds kept | 4.10 closing paragraph | Existing T5–T10 and recovery tests, unchanged |

### Open dependencies and feasibility questions

1. **Local model on your PC:** whether your Windows 11 Home PC's memory and graphics hardware can run a classifier of acceptable quality and speed (D22a). This must be baselined before Stage 7.
2. **Email access:** read-only mail scopes from Google or Microsoft may require app verification or periodic re-authorization for a personal app. Confirm before Stage 5 and Stage 7.
3. **Round-the-clock monitoring vs D5:** a rented cloud host would process private email off your PC (D22c). A home always-on hub avoids this.
4. **Reputation services:** checking links with an outside service sends data off the PC (D22b).
5. **Android:** notification access, phone makers' battery-saving restrictions, and Play Store policy for the native app (6c).
6. **Devices and cameras:** vendor APIs differ; camera monitoring raises bystander-privacy and legal questions (§15.6).
7. **Detection targets:** missed-event and false-alarm targets need a labelled test set, ideally from your own mail, which itself is private data handled under D5.
8. **Cost figures:** accurate estimates depend on each provider's published pricing and usage records being available.

## Change log — v1.3.2

Two targeted corrections. Guardian, security, privacy (D5), action approvals, the architecture and the stages are unchanged, and Stage 0 is still not approved.

- **D4, Critical blocked entirely.** No approval path exists on any device, local or remote; the architecture's "separate strong path" for Critical is deliberately not built. Updated: D4 in sections 2 and 2.1, D16, 4.5, the phone plan (4.7), the Stage 2.5 test, and the 11.3 checklist. New tests T16 (refused everywhere, no grant possible) and T17 (no reclassification at run time) in Stage 1a.
- **No arbitrary usage limits or default spending cap (D9, decided by you).** New section 4.10 separates Kairu's own use (no quotas, only runaway-safety bounds), local models (no fee, limited by hardware) and cloud models (provider charges and provider-imposed limits, explained openly). Costs are shown before each cloud send and as running totals; a cap or alert exists only if you choose one. Updated: D9 in sections 2 and 2.1, 3.2 (Conductor), Stage 1b (model adapter and its budget test), 4.6, 9.2, risk 11.1, stop rules 11.2, the status table and 11.3. Three new Stage 1b tests.

## Change log — v1.3.1

One correction to D5 enforcement; the egress gate, Guardian approval, content-hash binding, secret scanner, audit logging, tests, architecture and stages are unchanged.

- **Removed:** the rule that typing a message counts as approval to send it to a cloud model (4.9).
- **Now:** every send of private information, including what you type, needs explicit approval on a screen that shows the destination and exactly what will be sent; approvals are never remembered (4.9, 3.1, 4.7, sections 2 and 2.1).
- **Unchanged and restated:** sensitive data and secrets are blocked from cloud models even with approval; secrets never enter any model's context (4.9).
- **Tests:** six new Stage 1b checks for typed-message approval; one new Stage 4 check for spoken requests, with a note that local speech recognition suits D5.

## Change log — v1.3

A targeted correction pass; no architecture, terminology, stage, safety control, test or requirement was removed.

- **Notifications consistent everywhere:** basic notifications in Stage 2.5; quiet hours and per-mission settings in Stage 5. Two Stage 5 tests moved to Stage 2.5; Stage 5 now tests its own settings.
- **Status model:** the last "Kairu home is asleep" test now uses "Hub unreachable since … — last reported: …".
- **D5 decided and enforced in code:** new section 4.9 (egress gate, labels, fail-closed), six Stage 1b tests, a Stage 0 classification policy.
- **Decisions:** D4 and D5 decided by you; D2 accepted; D1 in progress with a read-only inspection record (all three repositories empty on GitHub); D7 and Windows Hello timing aligned with D20.
- **Windows 11 Home:** recorded as confirmed; D18 options for Home; new compatibility gate CG-1 (10.1) before any code execution or self-repair.
- **Status section** separating planned from implemented and verified.

## Correction map (v1.3)

| # | Correction | Sections changed | Tests added, changed or moved |
| --- | --- | --- | --- |
| 1 | Notification timing | Section 2 later-decisions table (notification cadence); Change log v1.1 (Stage 5 row); Stage 5 Builds and its v1.1 note; 4.6 costs (web push now Stage 2.5); 7 Technologies (Notifications row and v1.1 list) | Moved to Stage 2.5 (v1.3 list): approval-request notification; finished, failed and going-to-sleep notifications; no private content on any notification. Stage 5 now: "completion only" setting, urgent approvals during quiet hours, quiet hours on every device. |
| 2 | "Hub unreachable since …" status model | Stage 2.5 completion list | "PC asleep" test rewritten: "Hub unreachable since \<time> — last reported: going to sleep", or "reason unknown" |
| 3 | D5 enforced in code | Section 2 (D5 row), 2.1, 3 (quarantined reader note), new 4.9, Stage 0 additions, Stage 1b (model adapter) | Stage 1b: six new egress-gate tests. Stage 0: classification policy approved by you. |
| 4 | Your decisions D1, D4, D5 | Section 2 (D1, D2, D4, D5 rows and status), 2.1 rewritten, Stage 0 (D1 inspection record; D2–D7 wording), 11.3 checklists | Stage 0: "D1 closed with its inspection record and your decision" |
| 5 | Windows 11 Home and gate CG-1 | Section 2 (D18), 2.1 (facts), 7 (Code sandbox row), 9.3 (Code sandbox and Windows Hello rows), 10 (deferred row), new 10.1, Stage 3 (RecallOps), Stage 8 (procedure compiler), 11.3 | CG-1: six gate criteria, including an isolation suite re-run after every update |
| 6 | Contradiction sweep | D7 row and 9.3 (passkeys at Stage 2.5 via D20; native Windows Hello at Stage 7); D15 row and Stage 6c (Android settled) | — |
| 7 | Stage 0 boundary kept | Status section; 11.3 | Stage 0 not approved; no code; no repository changed |

## Change log — v1.2

v1.2 checks v1.1 against your confirmed requirements (Windows PC hub, Windows laptop, Android phone) and fixes what the audit below found. The architecture, terminology, safety model and staged rollout are unchanged.

- **Locked phone, corrected.** Missions run on the hub, so they always continue when the phone locks; phone-side tasks exist only in the optional native app (6c), under Android's limits (4.7).
- **Phone plan made explicit** — chat, voice, status, approvals, Stop and notifications — with the stage each arrives in and its limits (4.7).
- **Notifications moved earlier:** basic notifications arrive in Stage 2.5 instead of Stage 5.
- **Phone voice defined:** push-to-talk in the app, processed by the hub's speech pipeline, foreground only (Stage 4).
- **Hub reliability:** auto-start, sleep and shutdown handling, and restart recovery added to Stage 1b; new decision D19.
- **Honest offline states:** devices report "hub unreachable since …" rather than guessing "asleep"; a Stop that can't arrive is reported as not delivered; optional "pause if unattended" for missions (4.4).
- **Security additions:** passkey step-up (new D20), non-copyable device keys, revocation in two layers, the stolen-PC case, and push-service privacy (4.5).
- **Decisions:** D2, D6, D13 and D15 settled by your requirements; D1, D4 and D5 are the only ones needing your input before Stage 0 (2.1).
- **Tests:** 17 new completion checks across Stages 1b, 2.5, 4 and 6c.

## Audit of v1.1 against your confirmed requirements

v1.1 covered the shape of the multi-device design. It had one contradiction (locked-phone tasks), two gaps (notifications came too late, and the hub didn't restart itself) and four ambiguities: phone voice, Stop when the hub is unreachable, how a device knows the hub is asleep, and where device keys live. All are corrected in v1.2; nothing in the architecture or the safety model changes.

| # | Requirement | v1.1 | Gap or ambiguity found | v1.2 correction | Test that proves it |
| --- | --- | --- | --- | --- | --- |
| R1 | One Kairu across Windows PC, Windows laptop, Android phone | Covered (section 4, ADR-000) | Laptop and phone operating systems were still an open decision (D15) | D15 recorded as confirmed; the laptop becomes a Windows node in 6a | T12–T15; the cross-device duplicate tests in Stage 2.5 |
| R2 | Windows PC is the initial hub | Covered (D13, 4.2) | After a reboot or a Windows Update restart, the hub didn't start by itself; behaviour before you sign in was undefined | New decision D19 (how the hub starts); auto-start and resume added to Stage 1b | Restart the PC: hub returns, missions resume, nothing runs twice |
| R3 | Laptop and phone connect securely to the same hub | Covered (Stage 2.5, 4.5) | Didn't say the same secure path works at home and away, or that the Android private-network app must stay on | Stated in 4.5; tested on home Wi-Fi and mobile data | Connect from both networks; nothing reachable from the internet |
| R4 | Phone: chat | Covered (Stage 2.5) | — | Listed in the phone plan (4.7) | Chat from the phone |
| R5 | Phone: voice where supported | Partly: Stage 4 voice was designed for the PC | How phone audio reaches the hub, and what "where supported" means, were not defined | Stage 4 adds push-to-talk in the phone app: audio goes to the hub's speech pipeline, the spoken reply plays on the phone; never while the phone is locked or the app is in the background | Phone voice tests in Stage 4 |
| R6 | Phone: task status | Covered (Stage 2.5) | The offline view said "Kairu home is asleep", but a phone cannot tell asleep from off or offline | Status now says "hub unreachable since …", plus the last reason the hub reported, if any | Cut the PC's network; check the wording |
| R7 | Phone: approvals | Covered (Stage 2.5, PIN for High tier) | Approving from the lock screen was undefined; typing a PIN on a phone is clumsy | Approvals never complete from the lock screen; a passkey (fingerprint or screen lock) can replace the PIN for step-up (new D20) | Try to approve from a locked phone |
| R8 | Phone: Stop | Covered | If the PC is running but unreachable, a Stop from the phone cannot arrive; v1.1 implied it always works | The phone says "Stop not delivered" and never claims work stopped; missions can opt to pause themselves if the hub loses every remote device for a set time | Cut the hub's network during a mission and press Stop |
| R9 | Phone: notifications | Stage 5 only | Too late: Stage 2.5 approvals had no alert, and a locked phone heard nothing | Basic notifications (approval needed, mission finished or failed, hub going to sleep) move to Stage 2.5; Stage 5 adds quiet hours and per-mission settings | Notification arrives on a locked phone with no private content |
| R10 | Supported tasks continue while the phone is locked | **Contradicted:** 4.7 listed "acting while the phone is locked" as not promised | Two meanings were mixed: tasks running on the hub, which the phone only watches, and tasks running on the phone itself | Hub tasks always continue when the phone locks. Phone-side tasks exist only in the optional native app (6c), under a visible foreground notification and within Android's limits (4.7). | Lock the phone mid-mission; the mission finishes and notifies |
| R11 | Document hub asleep, offline, shut down | Covered (4.4) | Missing: restarts and Windows Update, Modern Standby, hub running but unreachable, a "going to sleep" notice | 4.4 rewritten with every case | Each row of 4.4 becomes a test |
| R12 | Device authentication | Covered (QR code plus PIN pairing, per-device keys) | Where device keys are stored, and what happens after a phone reset, were not stated | Keys are non-exportable: browser-held keys in Stage 2.5, Android Keystore in 6c; a reset phone must pair again | Copy a device's stored data to another browser; it is refused |
| R13 | Scoped permissions | Covered (D16, device-bound grants) | — | Unchanged | T12 |
| R14 | Device revocation | Covered | Revoked only inside Kairu; the device stayed on the private network; a stolen hub PC was not covered | Revocation in two layers: Kairu and the private network. Stolen PC: disk encryption plus removing it from the private network from another device | Revoke the phone; it can reach nothing |
| R15 | Secure remote access | Covered (no open ports, mutual authentication, HTTPS) | Didn't say that phone notifications pass through Google's push service | Stated in 4.5; notification content is encrypted and generic | Inspect a notification's content |
| R16 | Always-on hub only later, if needed | Covered (6b, optional) | — | Unchanged | — |

## Change log — v1.1

Kairu becomes one assistant you can reach from your PC, laptop and phone, built as **one home hub with many devices** — never three assistants. The first version stays practical and affordable: Kairu 0.1 still runs only on your PC, and the multi-device design is built into its foundations so later stages extend it rather than rework it.

| Area | v1.0 | v1.1 |
| --- | --- | --- |
| Device model | One Windows PC | One hub (a single Kairu Core and Guardian) plus devices that are clients or nodes — new section 4 |
| Hosting path | Local only | Staged: hub on your PC (Stages 0–2) → secure remote access to that hub from laptop and phone (new Stage 2.5) → optional always-on hub (Stage 6b, decision D13) |
| Stage 0 | Repo, CI, decision records | Adds the "one Kairu, one hub" decision record, a versioned client API contract, a remote-access threat model, and repo rules for Claude Code |
| Stage 1a | Single-device safety skeleton | Adds device IDs on every session, grant, command and audit record; single-writer mission log with fencing; all clients go through one API. Four new tests (T12–T15). |
| Stage 1b | Local web UI | The UI uses only the same authenticated API remote devices will use; the server listens on your PC only |
| Stage 2.5 | Did not exist | Laptop and phone access over a private network, device pairing, per-device permissions, remote Stop, encrypted backups |
| Stage 5 | Auto Mode | Adds phone approvals for Auto Mode. Notifications were later split (v1.2–v1.3): basic ones in Stage 2.5; quiet hours and per-mission settings in Stage 5. |
| Stage 6 | Android and handoff | Split into 6a laptop as a node, 6b optional always-on hub, 6c optional native Android companion |
| Decisions | D1–D12 | Adds D13–D18 (hosting path, remote access method, device operating systems, per-device permissions, PC power policy, disk encryption) |
| Workflow | Not described | Claude Chat for planning and review; Claude Code on your PC for implementation and tests (section 4.8) |

**Unchanged:** the blueprint and the architecture remain the sources of truth; every acceptance test and approval gate stays; Android and cross-device work stay in their later stages; nothing here promises unrestricted phone control or background microphone or camera access. The hub-and-satellite model is the one the architecture already describes for Stage 6 (Arch 12.4); v1.1 prepares for it from the first commit and brings browser access forward.

## 1. Starting point

Kairu is a design-complete, code-free project, which is the right place to start from. The blueprint (v0.1) and the architecture (v1.0) define behaviour, boundaries and acceptance tests before any code exists, so the build can be test-first from the very first commit with nothing to untangle.

This replaces my earlier audit conclusion. The empty GitHub repositories are expected, not a gap. Every feature is correctly classified **DESIGNED BUT NOT IMPLEMENTED**, and that is the baseline this plan builds from.

This plan keeps the architecture as written. It changes only the *order* and *granularity* of work: it splits the blueprint's Stage 1 into two milestones so a usable Kairu exists early, and it marks which features wait for a platform permission or an external service. References like §6.3 point to the blueprint; "Arch 4.2" points to the architecture document.

## 2. Decisions before coding

Seven decisions block the first line of code, three more are needed before Kairu talks to a model, and two before it touches files or the web. Everything else in the blueprint's open-decision list can wait, because a safe default covers it until its stage arrives. Set the Status column as you decide.

| # | Decision | Recommended default | Why | Needed by | Status |
| --- | --- | --- | --- | --- | --- |
| D1 | Official repository | `sungjenwoo/kairu`, **private**. Inspect `Kairuu` and `kairu-claude`, keep anything useful, then decide whether to archive them (2.1) | One home avoids forks; private limits damage if a key is ever committed by mistake | Stage 0 | Pending |
| D2 | Primary platform | Settled: your Windows 11 Home PC is the hub; the Windows laptop and Android phone join it from Stage 2.5 | Full process control, no mobile background limits, easiest to test (§24 says pick one) | Stage 0 | Accepted as recommended |
| D3 | Language and runtime | Python 3.12 for the core and tests | Strongest library support for models, voice and testing (Arch 12.2) | Stage 0 | Pending |
| D4 | Approval policy | **Decided by you:** Low and Medium proceed within approved scope; High needs confirmation; Critical is blocked entirely: no approval path exists on any device, local or remote | The blueprint's provisional default (§4); can be tightened later, never silently loosened | Stage 1a | Accepted as recommended |
| D5 | Where data lives | **Decided by you:** everything is stored on the hub PC; sensitive data and secrets never leave it; other private information, including what you type, goes to a cloud model only after you approve that send on a screen showing the destination and content. Enforced in code, not by prompt instructions (4.9). | Matches §15.3 minimization and privacy-class routing (Arch 5.7) | Stage 1a | Changed |
| D6 | First interface | A local web page served on your PC (localhost), plus a command line for development | Fastest to build and test; a packaged desktop app can wrap it later without rework | Stage 1a | Pending |
| D7 | Master authentication for v0.1 | Your Windows login session + a Kairu PIN for High-tier confirmations; browser passkeys on remote devices from Stage 2.5 (D20); native Windows Hello integration in Stage 7 | Gives AAL1 and AAL2 (Arch 10.2) without platform integration work on day one | Stage 1a | Pending |
| D8 | Reasoning model provider | One cloud model API behind the provider-neutral adapter; a local model is optional later | Best reasoning quality for Mind now; the adapter keeps the choice reversible | Stage 1b | Pending |
| D9 | Spending and usage limits | Decided by you: no fixed cap and no usage quotas. Costs are shown openly (4.10); a cap or alert exists only if you choose one, and is then enforced in code | §24 asks for a budget decision before paid services; yours is no default cap, with full cost visibility and provider limits explained | Stage 1b | Changed |
| D10 | Personality baseline | Friendly, concise, light humour, English; no name overuse | Persona spec v1 (Arch 8.1); easy to change later | Stage 1b | Pending |
| D11 | First integrations | Local files in one approved folder, and one web search service | Smallest useful pair; both read-only first (§24: start with one or two) | Stage 2 | Pending |
| D12 | Draft or send messages | Drafts only until Auto Mode (Stage 5) | Keeps every external side effect out of the first versions | Stage 2 | Pending |

**Multi-device decisions (new in v1.1).** D13 and D15 shape Stage 0's design records; the rest are needed only when remote access arrives in Stage 2.5.

| # | Decision | Recommended default | Why | Needed by | Status |
| --- | --- | --- | --- | --- | --- |
| D13 | Hosting path | Staged: hub on your PC now; remote access to it in Stage 2.5; decide on an always-on hub in Stage 6 using real usage data | Cheapest and safest start; the hub-and-node split makes a later move a deployment change, not a redesign (section 4.2) | Stage 0 (direction) | Accepted as recommended |
| D14 | Remote access method | A private encrypted network between your devices (WireGuard-based, e.g. Tailscale or self-managed WireGuard), with no ports open to the internet | Nothing on the public internet to attack; no domain or server needed | Stage 2.5 | Pending |
| D15 | Laptop and phone operating systems | Settled: Windows laptop, Android phone | Decides what Stage 2.5 tests on and whether Stage 6c is Android or iPhone | Stage 0 | Accepted as recommended |
| D16 | Per-device permissions | Phone: chat, status, Low and Medium approvals, Stop; High tier needs the PIN; Critical blocked entirely (D4). Laptop: same as phone until it becomes a node in 6a. | A lost or borrowed phone can do little harm; Guardian stays the authority (section 4.5) | Stage 2.5 | Pending |
| D17 | PC power policy | Keep the PC awake only while a mission is running; normal sleep otherwise | Missions can finish while you're away without the PC running all day | Stage 2.5 | Pending |
| D18 | Disk encryption on the hub PC | Your PC runs Windows 11 Home (confirmed): turn on Device Encryption if the PC supports it. If it doesn't, choose before Stage 2.5 between a supported third-party full-disk encryption tool and upgrading to Windows Pro. | The hub holds memory, audit and mission history; a stolen PC must not expose them | Stage 2.5 | Pending |

### 2.1 Decision review (v1.3)

You have decided D4, D5 and D9, and your requirements settle D2, D13 and D15 (D6 is a recommendation that stands unless you object; corrected in v1.3.7). D1 is in progress: the GitHub inspection is done, but it closes only after your preserve-and-archive decision. Nothing in any repository has been changed.

| Decision | Where it stands | Status | Needed by |
| --- | --- | --- | --- |
| D1 Official repository | Proposed: `sungjenwoo/kairu`, private (it is public today). Read-only inspection, 18 Oct 2026: `Kairuu`, `kairu-claude` and `kairu` itself have no branches, tags or commits on GitHub (`git ls-remote` returns nothing; GitHub shows "This repository is empty"), so nothing on GitHub needs preserving. Not inspected: any local copies on your PC or laptop. | **In progress — not complete.** Closes when you (1) confirm no local copies need preserving, (2) decide whether to archive the other two, and (3) make `kairu` private as a Stage 0 step. | Stage 0 |
| D2 Primary platform | Your Windows 11 Home PC is the hub | Settled | — |
| D3 Language and runtime | Python 3.12 | Stands unless you object | Stage 0 |
| D4 Approval policy | Low and Medium proceed within approved scope; High needs confirmation; Critical is blocked entirely: no approval path exists, local or remote. This deliberately narrows the architecture's "separate strong path" for Critical (Arch 10.2, 10.3): that path is not built. Risk-tier rules are policy-as-code and change only through a reviewed release, never at run time. | **Decided by you** | Stage 1a |
| D5 Cloud data boundary | Sensitive data and secrets never leave the hub PC; other private information, including what you type, goes to a cloud model only after you approve that send; enforced in code (4.9). What counts as sensitive is written down in Stage 0. | **Decided by you** | Stage 1a |
| D6 First interface | One web app served by the hub, on the PC now and the laptop and phone from Stage 2.5 | Recommended; stands unless you object | — |
| D7 Master authentication | Windows session plus a Kairu PIN for Stages 1a–2; passkeys on remote devices via D20 | Stands unless you object | Stage 1a |
| D13 Hosting path | PC hub now; always-on hub only later, if needed | Settled | — |
| D15 Laptop and phone | Windows laptop, Android phone | Settled | — |
| D18 Disk encryption | PC confirmed as Windows 11 Home: Device Encryption if supported, otherwise a choice before Stage 2.5; laptop edition still needed | Open | Stage 2.5 |
| D19 How the hub starts | (a) at Windows sign-in, the Stage 1b default, or (b) at boot as a background service | Open | Before Stage 2.5 |
| D20 Step-up on remote devices | Passkeys (fingerprint, screen lock, Windows Hello), PIN as fallback | Open | Stage 2.5 |
| D9 Spending and usage limits | No daily task, message or mission limits, and no fixed spending cap. Costs and provider limits shown openly (4.10). A cap or alert exists only if you choose one. | Decided by you | Stage 1b |
| D21 Guardian naming and structure | Proposed in v1.3.4: Guardian is the overall protection and authorization authority, made of the Guardian authority core (unchanged, the only authority) and Guardian monitors (no authority). The name "Sentinel" is retired (4.11). Awaiting your approval. | Open | Stage 7 |
| D22 Guardian monitoring: evaluation and hosting | (a) A local model for classification, brought forward from Stage 8 to Stage 7; (b) whether to use an outside link-reputation service, which sends links off the PC; (c) where round-the-clock monitoring may run: a home always-on hub fits D5, while a rented cloud server would process private email off your PC. | Open | Stage 7 |
| D23 Terminology source (new in v1.3.6) | Your revision prompts mention a five-plane architecture, a Control Plane, L0–L4 routing and an OpenJarvis foundation. None of these appears in the blueprint, Architecture v1.1 or this plan. Options: (1) the architecture's terms are final; (2) supply the source, such as Kairu v0.2 material, and reconcile each term in an ADR; (3) give a mapping onto the architecture's terms. Interim rule: the architecture's terms govern. Proposed resolution (v1.3.7): ADR-001 and ADR-002. OpenJarvis is a real alpha local-first framework with five primitives and no authorization model, so it is recommended as a possible local-model backend, not as the foundation of the authority core. | Open | Stage 0, before Stage 1a |

**Facts:** PC edition confirmed as Windows 11 Home. Still needed: the laptop's Windows edition, your Android version and phone model, and whether the PC normally sleeps or shuts down at night.

**D22 options (v1.3.5)** — laid out for your decision; none is selected, and D22 stays open.

| Question | Options | Privacy and security | Dependencies | Cost or hardware | Not guaranteed until you decide |
| --- | --- | --- | --- | --- | --- |
| (a) Local-model classification at Stage 7 | 1. Bring a local model forward to Stage 7. 2. Rules only at Stage 7. 3. Postpone model-based analysis to Stage 8. | All three keep mail content on the PC, so D5 is met | Option 1 needs a hardware baseline on your PC | Option 1: no API fee, but needs memory, graphics capacity, storage and power. Options 2–3: none extra. | Detection quality beyond simple rules |
| (b) Outside link-reputation service | 1. None — local checks only. 2. A service, sending only links (or hashes where supported), after a D5 review. 3. Ask you per link. | Options 2 and 3 send links off the PC, which can reveal what you received | A service account and its terms | Free and paid tiers exist; none chosen | Detection of known-malicious sites beyond local checks |
| (c) Where continuous monitoring may run | 1. Hub PC only, with gaps when it is off. 2. A home always-on machine (6b). 3. A rented cloud server. | Options 1–2 keep data at home (D5). Option 3 processes private mail off the PC, which conflicts with D5 unless you change D5. | Options 2–3 need Stage 6b | Option 2: one-time hardware plus electricity. Option 3: monthly hosting. | Any monitoring while the PC is off |

These can safely wait, with the default that applies until then:

| Decision (§24) | Default until decided | Decide by |
| --- | --- | --- |
| Master returns during Auto Mode | Pause at a safe checkpoint, summarize, ask | Stage 5 |
| Failure retries | Bounded retries for transient failures only, then pause | Stage 1a uses the default |
| People memory | Off | Stage 3 |
| Memory changes | Confirm anything sensitive | Stage 3 |
| Voice: local, cloud or hybrid | No voice | Stage 4 |
| Ambient capture | Off; not built | Stage 4 |
| Languages | English only | Stage 4 |
| Notification cadence | From Stage 2.5: approval needed, mission finished or failed, hub going to sleep. Stage 5 adds quiet hours and per-mission settings. | Stage 5 |
| Proactive assistance, Guardian protection monitoring and recognition | Off; not built | Stage 7 |

## 3. The smallest useful first version

**Kairu 0.1 is a safe text companion on your Windows PC.** You chat with it in a local web page, it answers and reasons with a real model, and it can read and summarize files in one folder you approve. Every request runs the full architecture path: Mind → Guardian → Conductor → Action Gateway → Verifier → truthful report. Emergency stop works throughout.

It is deliberately small in features but complete in structure. Every later capability — research, file edits, memory, voice, Auto Mode, devices — plugs into the same Guardian, mission engine and Verifier, so 0.1 proves the parts that are hardest to retrofit.

### 3.1 What you can do with Kairu 0.1

- Have a natural text conversation; Kairu keeps short-term context within the session. Each message goes to the cloud model only after you approve it on a screen showing the destination and the content (D5, 4.9).
- Ask questions answered from the model's knowledge, clearly labelled as *not live*.
- Say "summarize the notes in my Kairu folder" or "what does report.pdf say about X?" — Kairu lists and reads files in the approved folder only.
- Watch a request on the mission board, approve or deny gated steps, and press Stop at any time.
- Open the activity log to see what Kairu did, with which permission, and what evidence backs it.

### 3.2 What's in, and how minimal

| Part (architecture section) | In 0.1 | Kept minimal by |
| --- | --- | --- |
| Coordinator and router (Arch 4.3) | Yes | Reflex route for stop, status and mute only; Standard route for everything else; no Deep route yet |
| Mind (Arch 4.3) | Yes | Intent Interpreter, Request Classifier, Planner, Decision Selector, Response Composer. Critic and Deliberator arrive in Stage 2. |
| Conductor (Arch 4.4) | Yes | Mission compiler, mission engine, safety bounds (steps, time, retries) and cost metering, checkpoints, idempotency, basic recovery, progress events. Sequential scheduling; no agents yet — tools only, per the "tool first" ladder (Arch 5.1). |
| Guardian (Arch 10) | Yes, in full | Session plus PIN identity, deny-by-default policy, plan-bound grants, approvals, Safe Mode, emergency stop, hash-chained audit ledger |
| Action Gateway and Tool Registry (Arch 9) | Yes | Two read-only tools: list folder and read file, both limited to one approved folder |
| Verifier (Arch 3, §14) | Yes | V1 and V2 checks for reads (re-read and compare) |
| Memory (Arch 6) | Partly | Immediate context and mission working memory only; no durable memory |
| Persona engine (Arch 8) | Yes | Persona spec v1, epistemic labels, claim–evidence linter |
| Interface (Arch 7.5) | Yes | Chat, mission board, approval inbox, activity log, Stop button |
| Observability (Arch 13.1) | Yes | Correlation IDs on every step; latency and cost per request |

**Also in 0.1 — the quarantined reader (Arch 10.5):** a single model call with no tools that turns file text into a typed summary. Mind never sees raw file text, so a malicious file cannot give Kairu orders. Because reading files is 0.1's main feature, this defence cannot wait for Stage 2. Under D5, file text counts as private unless you label its folder otherwise, so Kairu asks before the reader sends it to a cloud model, and files labelled sensitive are never sent (section 4.9).

**Out of 0.1:** web research, any file changes, agents, durable memory, RecallOps, voice, Auto Mode, phone and other devices, recognition, proactive suggestions.

### 3.3 The next version: Kairu 0.2

Kairu 0.2 (end of Stage 2) adds web research with citations and safe file organization: rename, move and recoverable delete with preview and undo. It also brings in the first agents — research agent, source evaluator, critic and quarantined reader — and the Deep reasoning route. That is the point where Kairu becomes a daily-use assistant.

## 4. Multi-device design: one Kairu, one hub

Kairu runs as exactly one authoritative hub — one Kairu Core with Mind and Conductor, one Guardian, one memory, one audit trail — and your PC, laptop and phone connect to it as devices. Devices never run their own Mind, Conductor or Guardian, so there is no second assistant to disagree with the first and nothing to merge (§2.1, Arch 12.4).

&#91;embedded content: One hub, three devices\]

Devices send commands up and receive a live view and leased tasks down; everything that decides, authorizes or remembers stays in the hub.

### 4.1 Device roles

A device is a **client** (shows Kairu; sends requests, approvals and Stop), a **node** (a client that also runs local tools for things only that device can reach, such as its own files), or the **hub**.

| Device | Stages 0–2 | From Stage 2.5 | From Stage 6 |
| --- | --- | --- | --- |
| Windows PC | Hub, node and client | Hub, node and client | Node and client; also the hub unless D13 moves the hub to an always-on host (6b) |
| Laptop | Not connected | Client, in a browser | Node for its own folders (6a) |
| Phone | Not connected | Client, as an installable web app | Client; optional native companion (6c) |

In Stages 1a to 2 the hub and node roles run inside the same PC install, but they are separate parts of the code with an API between them. That is what lets the laptop become a node, or the hub move, without redesign.

### 4.2 Hosting options evaluated

| Option | How it works | Strengths | Weaknesses | Verdict |
| --- | --- | --- | --- | --- |
| A. Local only | Kairu lives on the PC; no remote access, ever | Simplest, cheapest | Fails the multi-device goal | Rejected |
| B. Cloud hub from day one | A rented server runs Core and Guardian; the PC is a node | Always reachable | Pays monthly before Kairu is useful; larger attack surface early; PC files still need a PC node; slows Stage 1 | Not now |
| C. Staged (recommended) | PC is the hub (Stages 0–2) → laptop and phone reach it over a private network (2.5) → optional always-on hub once usage proves the need (6b) | Cheapest; data stays at home; the same code path at every step; the hosting decision is made with real data | Remote use needs the PC on and awake until 6b | **Recommended** |
| D. A copy of Kairu on each device, synced | Three installs share state | Works offline everywhere | Three assistants in disguise: conflicting grants, duplicate actions, split memory | Rejected (breaks §2.1) |

### 4.3 How state stays consistent across devices

**Mission state — one writer.**

- Only the hub's Conductor writes to the mission log. Devices send commands (start, approve, deny, cancel, Stop) and receive a live, read-only view.
- Every command carries the device ID, a signed session and a request ID. A tap repeated over a flaky phone connection arrives twice but runs once.
- When an action must run on a node (say, reading a file on the laptop), the hub hands it out with a lease and a fencing token. The node runs it once under its idempotency key and returns evidence. A late result from an expired lease is rejected, so a reconnecting device can never cause a second action.

**Permissions — one authority.**

- Only the hub's Guardian creates grants. Each grant names the one device allowed to use it; a grant made for the PC is useless on the phone.
- Approving on the phone sends a request to the hub's Guardian, with a PIN step-up for High tier. The phone never holds authority itself.
- Grants are short-lived and a revocation list reaches every device; a lost phone is revoked in one action and its sessions end.
- From Stage 6a, a node can check a grant while briefly offline (capability tokens), but can never create or widen one.

**Memory — one store.**

- Memory stays on the hub. Devices ask through the hub's read path, whose scope filter runs before any search (Arch 6.4), so each device and session sees only what it is allowed to.
- No memory copies on devices by default. A later option is a small encrypted, expiring cache of low-sensitivity items; deletions reach it as tombstones.

**Never synced:** secrets (each device keeps its own in its operating system's keystore), raw audio, and the ambient buffer.

These become acceptance tests: no action runs twice across devices; no grant works on a device it wasn't issued to; Stop from any enrolled device halts work everywhere; every Guardian decision is made at the hub.

### 4.4 When the PC is asleep, off, offline or unavailable

While the hub lives on your PC (until Stage 6b, if ever), Kairu is only as available as the PC. It never pretends otherwise, and it never stores up actions to run later without fresh approval (§12.5).

| Situation | While the hub is on your PC | After an optional always-on hub (6b) |
| --- | --- | --- |
| PC is going to sleep | The hub catches Windows' sleep signal, checkpoints running missions and sends "Kairu hub going to sleep — 2 missions paused" to your devices. If D17 allows and a mission is running, Kairu keeps the PC awake until the mission finishes instead. | Tasks needing the PC wait; the hub keeps running. |
| PC asleep | The hub is unreachable. Devices show "Hub unreachable since 21:40 — last reported: going to sleep". No commands are accepted, and nothing typed meanwhile runs later. Waking the PC remotely is not promised. | Same as above. |
| PC shut down by you | As asleep, with "shutting down" as the last reason. At the next start (D19), missions resume from checkpoints and ask again for any expired grant. | Same as above. |
| Power cut or crash | No notice can be sent; devices show "unreachable — reason unknown". On restart, missions resume from checkpoints; an action that was mid-way is inspected before any retry (T6). | Same as above. |
| Windows restarts for updates | Like a shutdown followed by a start. With D19 (a), Kairu stays offline until you sign in; with (b), it returns after boot. Setting Windows active hours reduces surprise restarts. | The hosted machine needs its own update schedule. |
| Modern Standby (some PCs keep a network connection while asleep) | Treated as sleep: missions pause. Work during standby is not promised. | — |
| PC on, but no internet | On the PC: status, approvals and Stop work. Mind cannot think while the model is in the cloud, until an optional local model (Stage 8). Missions needing the model or the web pause. Laptop and phone cannot reach the hub. | The hub is unaffected; the PC node shows offline. |
| PC on and online, but your phone can't reach it (private network trouble) | The hub keeps running missions. A Stop from the phone cannot arrive: the phone says "Stop not delivered" and never claims work stopped. Missions you mark "pause if unattended" pause by themselves after the set time with no contact from any device. | Same, for the hosted hub. |
| Laptop or phone offline | Shows cached status labelled stale; sends no commands and stores none for later. Notifications arrive when it reconnects, each with its time; opening one shows the current state. | Same. |
| Hub software crashes, PC fine | Guardian, a separate process, keeps Stop and the audit log working. Core restarts automatically and resumes from checkpoints. | Same. |
| A grant expires while a device is offline | The action never runs late; Kairu asks again. | Same. |

D17 (keep the PC awake only while a mission runs) covers the most common case: you start a mission at your desk and check on it from your phone.

### 4.5 Security requirements for remote access

Stage 2.5 cannot close until all of these are true:

- **No open ports to the internet.** The hub listens only on your private device network (D14) and on the PC itself.
- **Device pairing.** A new device joins only by scanning a QR code shown on the PC and entering your Kairu PIN. Each device gets its own key pair, and can be renamed or revoked.
- **Mutual authentication on every connection**: device key plus session; short sessions; PIN step-up for High tier.
- **Per-device permission profiles** (D16). Critical-tier actions are blocked entirely (D4): no device, local or remote, can approve them.
- **Disk encryption on the hub PC** (D18) and a screen lock on every device.
- **PIN rate limits and lockout.** Attempts from unknown devices are logged and can trigger Safe Mode.
- **Device ID on every audit record**, command and approval.
- **Stop on every enrolled device**, handled by Guardian.
- **Encrypted backups** of the hub's mission log, memory and audit, with a tested restore.
- **Lock-screen privacy**: notifications show generic text by default, never memory or message content.

**Added in v1.2:**

- **One secure path, home or away.** Laptop and phone use the same private network whether they're on home Wi-Fi or mobile data. The private-network app stays on, as an always-on VPN on Android.
- **Device keys cannot be copied.** In Stage 2.5 the web app holds a non-exportable key in the browser; the native app (6c) uses the Android Keystore. A reset phone or cleared browser must pair again.
- **Revocation in two layers.** Revoking a device removes it from Kairu and from the private network, so it can no longer even reach the hub.
- **Stolen hub PC.** Disk encryption (D18) and your Windows sign-in protect the data; you remove the PC from the private network from another device; the Kairu PIN and passkeys are needed for anything sensitive.
- **Step-up on remote devices** uses passkeys (fingerprint, screen lock or Windows Hello) per D20, with the PIN as fallback.
- **Push notifications** reach Android through Google's push service. Their content is encrypted end to end and kept generic, so the service sees neither memory nor message content.

### 4.6 Costs and external services this adds

Multi-device use adds almost no running cost until you choose an always-on hub, because there is still only one Kairu calling the model. Prices change; check them before each stage.

| Item | Needed from | Approximate cost | Notes |
| --- | --- | --- | --- |
| Claude Code | Now | Your existing Claude plan | Used for implementation and testing |
| Reasoning model API | Stage 1b | Usage-based provider charges; no Kairu cap unless you choose one (D9, 4.10) | The main running cost; the same whether you use one device or three |
| Private GitHub repository | Stage 0 | Free |  |
| Private device network (D14) | Stage 2.5 | Free personal tiers exist for WireGuard-based mesh services; self-managed WireGuard is free | No domain or public server needed |
| HTTPS certificate on the private network | Stage 2.5 | Free | Browsers require HTTPS for installable web apps and notifications |
| Encrypted backups | Stage 2.5 | An external drive, or low-cost cloud storage | Restore must be tested |
| Web push notifications | Stage 2.5 | Free (browser push services) |  |
| Always-on hub (optional, 6b) | Stage 6 | A small rented server is typically around US$5–15 a month; or a one-time mini PC plus electricity | Decide with usage data; a hosted hub also needs updates, monitoring and encrypted disks |
| Native phone app (optional, 6c) | Stage 6 | Android: free to sideload, one-time US$25 to publish on Google Play. iPhone: Apple Developer Program, US$99 a year. | The web app avoids both |

### 4.7 Phone plan (Android)

The phone is a client of the hub: work runs on the PC, and the phone shows it, asks, approves and stops. That is why missions keep going whatever the phone is doing — locked, in a pocket or out of signal.

| Capability | From | How it works | Limits |
| --- | --- | --- | --- |
| Chat | Stage 2.5 | Installable web app over the private network | Needs a connection to the hub; each cloud send needs your approval (D5, 4.9) |
| Task status and mission board | Stage 2.5 | Live view of every mission; labelled stale when the hub is unreachable | — |
| Approvals | Stage 2.5 | Low and Medium in the app; High needs step-up (passkey or PIN, D20); Critical is blocked entirely (D4) | Never completed from the lock screen |
| Stop | Stage 2.5 | One button, handled by Guardian, halts work everywhere | Cannot be delivered if the hub is unreachable; the phone says so |
| Notifications | Basic in Stage 2.5; full in Stage 5 | Web push to the installed app: approval needed, mission finished or failed, hub going to sleep; Stage 5 adds quiet hours and per-mission settings | Android battery saving can delay delivery; lock-screen text is generic |
| Voice | Stage 4 | Push-to-talk while the app is open; audio streams to the hub's speech pipeline; the spoken reply plays on the phone | Not while the phone is locked or the app is in the background; needs the browser's microphone permission; no wake word on the phone |
| Phone-side tasks | Stage 6c (optional native app) | Short tasks on the phone itself — for example, sending a shared file or link to Kairu, or keeping a voice session open — run as an Android foreground service with a visible notification | Android may still stop them; they then pause and report. Each is listed in the phone's Capability Registry. |
| Protection alerts (Guardian, 4.11) | Stage 7 | Alerts by level: daily digest, normal notification, priority for urgent threats | Same notification limits as above; watching the phone's own notifications needs the native app (6c) and stops while the phone is off |

**When the phone is locked:**

- Missions on the hub keep running; locking the phone changes nothing for them.
- Notifications still arrive, with generic text; details appear only after unlocking.
- Approving needs the phone unlocked, plus step-up for High tier.
- Stop needs the phone unlocked in Stage 2.5. Allowing Stop straight from the lock-screen notification is considered for 6c, since stopping is always safe.
- Web-app voice ends when the screen locks. A voice session in the native app (6c) continues only if Android allows its foreground service.
- Phone-side tasks (6c only) continue under their visible notification, or pause and report if Android stops them.

**Not promised at any stage:** background microphone or camera, always-on listening on the phone, controlling other apps on the phone, or anything done without the hub.

### 4.8 How we build it: Claude Chat and Claude Code

- **Claude Chat** (this "kairu" project) holds the blueprint, the architecture and this plan. Planning, decisions, stage task lists and reviews happen here.
- **Claude Code on your PC** implements one approved stage at a time: on its own branch, tests first, run locally and in CI, ending in a pull request. It never merges to `main` without your approval.
- A **CLAUDE.md** file in the repository (Stage 0) gives Claude Code the standing rules: the sources of truth, the current stage's scope, tests-first, no secrets in code, and the stop rules in section 11.2.
- **The loop for every stage:** task list drafted in Chat → your approval → Claude Code builds and tests → evidence and pull request → review in Chat → your acceptance → next stage.

### 4.9 Cloud data boundary (D5) — enforced in code

D5 is enforced by one **egress gate** in code that every cloud model request must pass. Prompt instructions are never the control, because a model can be told — or tricked — into ignoring them. Status: PLANNED for Stage 1b; not implemented.

**Labels** (the architecture's privacy classes, Arch 6.2; "private" here is the architecture's *personal* class):

| Label | Examples | May go to a cloud model? |
| --- | --- | --- |
| Public | Web pages, published documents, Kairu's own instructions | Yes |
| Private — the default for anything unlabelled | Messages you type, your files, notes, memories, earlier conversation | Only after you approve that specific send |
| Sensitive | Defined in the Stage 0 policy — for example health, finances, identity documents, anything you mark sensitive | Never, even with your approval; local processing only |
| Secret | API keys, passwords, tokens | Never, even with your approval; never enters any model's context, local or cloud |

**How labels are set:** per-folder labels you choose; memory items carry their class from promotion (Arch 6.2); unlabelled content is private; and anything derived from labelled content — a summary, an excerpt, a translation — inherits the highest label of its sources.

**How the gate enforces D5:**

1. **One path out.** Only the egress gate holds model-provider credentials (from the secret broker). An architecture test fails the build if any other module imports a provider library or calls a provider address.
2. **Typed context only.** A model request is built from labelled fragments, each with its source ID. The request builder does not accept raw text, so nothing can enter a request without a label.
3. **Decision by highest label.** Secret or sensitive → refused, and no approval can override it: the work goes to a local model if one exists, otherwise the task pauses and says why. Private → sent only with a Guardian approval bound to the hash of the exact fragments and the destination, single-use and short-lived. Public → sent.
4. **Approval you can read.** Before anything leaves, the approval screen shows the destination provider and exactly what would be sent — your typed message and any files, excerpts or memories Kairu adds. You approve this one send, or the listed items (bound by hash) for this one mission; each new message needs its own approval. The screen never offers sensitive or secret content for approval.
5. **Backstop scanner.** Every outgoing request, including what you type, is scanned for keys, tokens, card numbers and ID numbers. A hit blocks the send whatever the label says.
6. **Fail closed.** If a label is missing, the fragment is treated as private. If Guardian is unavailable, no private content is sent.
7. **Audited.** Every send, refusal and approval is logged with labels, content hashes, destination and approval ID — never the content.

**Consequence to know:** until a local model exists, Kairu cannot reason over sensitive content. It can still run deterministic actions on sensitive files — list, move, delete to trash — without passing their content to any model. A local model is optional in Stage 8 and can be brought forward by a separate approval.

**Messages you type (v1.3.1).** Typing a message never counts as approval. What you type is private by default, like any other content, so before it goes to a cloud model Kairu shows an approval screen with the destination provider and the exact content to be sent — your message plus anything Kairu would add from files or memory. Nothing leaves until you approve that screen. Declining sends nothing; you can edit and try again, or keep the work local. Approvals are never remembered for future messages, and silence is never approval. Requests that need no cloud model — Stop, status, mute, and anything handled locally — need no approval.

### 4.10 Usage, cost and provider limits

Kairu sets no arbitrary limits on its own use: no daily task limit, no message limit, no cap on missions or devices, and no fixed spending cap unless you choose one (D9). The only real limits come from your hardware for local models, and from the provider's charges and rules for cloud models — Kairu shows both openly. Status: PLANNED; not implemented.

| Kind of use | Limits Kairu imposes | What actually limits it | Cost |
| --- | --- | --- | --- |
| Kairu's own use (chat, missions, tasks, notifications, devices) | None on volume. Only the existing safety bounds, which stop runaway behaviour rather than ration use: bounded retries, loop detection, each mission's step and time bounds, sized to that mission in its contract rather than a fixed global number, and delegation depth ≤ 1 (§4, §5.2, §13.2). | Nothing else | No charge from Kairu itself |
| Local models (optional, Stage 8, or earlier for sensitive work) | None | Memory (RAM and graphics memory), processor and graphics capacity, storage, power use and heat, speed and how many requests can run at once, model size and context length, and hardware and software compatibility. When the hardware is busy, Kairu queues work and says so. Local use is not unlimited. | No per-request API fee, but not free: hardware, electricity, storage and maintenance |
| Cloud models | None, unless you set a cap (D9) | The provider's rules: charges that may depend on tokens, requests or tools; quotas; concurrency limits; account restrictions; rate limits (requests or tokens per minute), usage tiers, spending limits on your provider account, maximum context length, outages, content policies, and model retirements. Kairu cannot remove these and never tries to get around them. | Usage-based charges from the provider, billed to your provider account |

**When a provider limit is hit,** Kairu tells you which limit and when it is likely to clear. It retries only within the existing bounded-retry rules, then pauses. It never switches to a different provider for private content without your approval under D5.

**When the cloud model is unavailable,** Kairu can use a local model or another supported route for work that can run there, labelled as such. Private content moves to a different cloud provider only with your D5 approval. Kairu says plainly when a task cannot be done without the cloud model, rather than claiming everything can run locally.

**Cost transparency (always on):**

- An estimated cost appears on the D5 approval screen before each cloud send.
- Running totals per day, per month and per mission appear in the interface.
- The current provider limit status is visible, together with any provider error messages, explained plainly.
- A monthly cost summary is available.

Also shown (v1.3.3), wherever the provider makes the information available:

- Whether each request runs locally or in the cloud, and with which provider.
- Estimates labelled as estimates; confirmed charges taken only from the provider's own usage records.
- A warning before any operation estimated to cost unusually much.
- Your provider credits or prepaid balance, if the provider reports them.

**Optional controls you may choose — none is on unless you turn it on:** a monthly cap, a per-mission cap, and an alert at an amount you pick. A cap you set is enforced in code by the Budget Manager: work pauses at the cap with an explanation and waits for you. You can also set a spending limit in your provider account; that is the provider's control, not Kairu's.

**Five things kept separate:** (1) a cap you configure in Kairu — none unless you choose one; (2) your provider's own billing limits; (3) credits or a prepaid balance on your provider account; (4) the hardware and running costs of local models; (5) provider rate limits and technical constraints. Having no cap is not permission to spend: buying credits, subscribing to a service, upgrading a provider tier or changing billing settings are financial actions that always need your confirmation (High tier) and are never done automatically.

This changes no safety rule. Guardian, the approval tiers (D4), the D5 cloud boundary and every action approval stay exactly as they are; only arbitrary usage quotas and a default spending cap are ruled out. Runaway protection stays — resource monitoring, bounded retries, cancellation, timeouts where needed, concurrency controls, checkpoints and recovery — and these guard reliability; they are never used as a daily task or message quota.

### 4.11 Guardian protection (Always-On Protection)

Guardian is Kairu's overall digital protection and authorization authority. Email is one of seven protection areas it covers across your PC, laptop, Android phone, applications, files, online activity, notifications and accounts — but only where operating-system permissions, available integrations, device state, service availability and tested feasibility allow. Kairu does not get access to everything automatically. Status: DESIGNED (planned); nothing is implemented or verified.

**How Guardian is organized (v1.3.4):**

| Layer | What it is | Authority |
| --- | --- | --- |
| Guardian authority core | The existing Guardian process (Arch 10): identity, policy, grants, approvals, Safe Mode, emergency stop and audit. It now also holds the **protection policy**: which sources may be watched, at what scope, and how alerts are delivered. | The only authority in Kairu. Deterministic, no model, separate process, fails closed — unchanged. |
| Guardian monitors | Technical components, each watching one kind of source under a read-only monitoring grant issued by the core. They analyse what they see and report typed events. | None. They cannot hold action grants, approve anything or change policy, and cannot import the core's internals. |
| Source integrations | Email, Windows, Android, browser and URL, files, and other connectors, each built and verified separately through the integration lifecycle (Arch 9.5) | None; they only carry data |

**Why the split matters:** monitors read untrusted content all day — email, web pages, notifications. Keeping them outside the authority core means a malicious message can at worst mislead a monitor's report; it can never grant itself anything. The core stays in Zone 0 and the monitors run in Zone 2 like other workers (Arch 10.1).

**Division of responsibility (v1.3.5)** — keeps the authority core small and deterministic:

| Part | Does | Never does |
| --- | --- | --- |
| Guardian authority core | Applies deterministic policy, validates permissions and authorization, decides whether an action may proceed; holds the protection policy as reviewed data | Analyse content, run a model, or change its own rules at run time |
| Guardian monitors | Collect and analyse authorized signals, detect possible threats, correlate evidence, report findings | Grant or hold action permissions, approve, change policy, disable a safeguard, or skip verification |
| Action Gateway, executors and Verifier | Execute only granted actions on the established path, and verify the outcome | Act on a monitor's finding without a Decision Package and a grant |
| Audit ledger and RecallOps | Record outcomes; support validated improvement | Turn reports into rules outside the learning safeguards below, or touch authorization rules (Zone 0, Arch 13.5) |

Protection policy — which sources are watched, at what scope, and with which alert thresholds — changes only through the same reviewed configuration path as other policy (Arch 10.4). Threat analysis can propose a change; it can never apply one.

**Naming (D21, updated).** Historical: v1.3.3 proposed a separately named "Sentinel". The current naming context is v1.3.4–v1.3.5, subject to D21. With this structure a separate name is unnecessary and would duplicate the monitors, so v1.3.4 retires "Sentinel": the monitors are Guardian monitors, and their ongoing work is a standing Guardian protection mission run by Conductor. D21 stays open until you approve the names "Guardian authority core" and "Guardian monitors".

**Protection areas — what, when and how:**

| Area | What Guardian looks for | Stage | Permissions and integrations | Processing |
| --- | --- | --- | --- | --- |
| A. Email, messages, communications | Suspicious messages, phishing, malicious links, dangerous attachments; important events, deadlines, opportunities and messages needing attention. States its uncertainty and separates verified facts from predictions. | 7, initial set (email); messages after 6c | Read-only mail scope (Google or Microsoft); Android notification access for messages | Local (rules, plus a local model if D22a chooses one); cloud only with D5 approval per item |
| B. PC and laptop protection | Permitted security events, suspicious downloads, relevant file changes, application behaviour and system warnings; safe, read-only investigation; recommended protective actions | 7, expansion 1 on the hub PC; laptop after 6a | Windows event logs and security-status information where readable (some need administrator rights); approved folders, including Downloads | Local |
| C. Websites and online activity | Phishing, scams, impersonation and malicious downloads in URLs and pages Kairu can access, with the evidence for each warning. "No known threat found" is never reported as "safe" or "legitimate". | 7, initial set for links in monitored items; browsing activity only through a future browser integration | Kairu's isolated browser for fetching, with no downloads run; optional reputation service (D22b) | Local; a reputation service only if approved under D5 |
| D. Files, applications, accounts | Accessible files and downloads, application events, account-security alerts and connected-service events; suspicious changes where observable | 7, expansions 1–2 | Approved folders only, never protected directories; account alerts as they arrive by email or provider API | Local |
| E. Android phone and notifications | Security alerts, relevant notifications and supported device events | 7, expansion 2, after the native app (6c) | Android notification access; notification permission (Android 13 and later); foreground service | Captured on the phone; analysed on the hub, locally |
| F. Cross-source correlation | Related events across email, devices, files, apps and online services — for example a phishing email followed by a password-reset alert. Patterns are labelled as possibilities, not facts, and alerts are ranked by evidence, severity, urgency and confidence. | 7, expansion 3, after at least two sources run stably | Only data already authorized for each source; no new access | Local; Mind on the local model route over typed events, never raw content |
| G. Future integrations | Further devices, accounts, apps and services, such as cameras or smart-home systems | Each after its own gate | Explicit permission, a defined data scope, a security review and verification for each; no promise of universal compatibility | Decided per integration; camera content local only |

| Area | OS and hardware dependencies | Main risks | Verification | Failure behaviour and recovery | Status |
| --- | --- | --- | --- | --- | --- |
| A | Mail-provider terms and verification for read scopes; local-model hardware (D22a) | Missed phishing; false alarms; instructions hidden in messages; private mail leaking | Labelled test set; injection suite; leakage checks | Source unreachable → shown as degraded; catch-up from the mail history position; no duplicates | Designed; blocked by the Stage 5 connector and, if D22a chooses one, the local model |
| B | Which Windows 11 Home signals a non-administrator process can read; security-status interfaces | Normal behaviour read as a threat; Kairu needing too-broad rights | Replayed event-log recordings; permission tests | A signal Kairu cannot read is reported as unavailable, never assumed clean | Designed; needs a feasibility spike |
| C | Sites that block automated fetching; reputation-service availability | False reassurance; visiting a malicious page | Known-bad and known-good URL sets; wording test for "no known threat" | Fetch fails → said so; no verdict claimed | Designed |
| D | Windows file-change notifications; protected folders; provider security-event interfaces | Over-collection; touching protected directories | Scope tests: protected and unapproved folders refused | Watcher restart → rescan of changes; gaps reported | Designed |
| E | Your Android version and phone maker; restricted settings for sideloaded apps (Android 13 and later); battery optimisation | The OS stops the app; missing permissions; reading other people's messages | Per-version permission tests on your phone | App stopped or phone off → shown as not monitored; catch-up limited to notifications still present | Designed; blocked by 6c and your phone details |
| F | Two or more stable sources; local-model capacity | Presenting coincidence as fact; profiling people | Correlation cases with true and false links; confidence labels | A missing source → correlation marked incomplete | Designed; depends on A–E |
| G | Each vendor's interface | Promising universal compatibility; scope creep | Integration lifecycle tests | Per integration | Process designed only |

| Area | Can observe once enabled | Cannot observe | Enabled only after |
| --- | --- | --- | --- |
| A | Messages in the authorized mailbox: headers, links, attachment types | Other mailboxes; messages deleted before Kairu read them; anything while the hub is off, until catch-up; content Kairu cannot decrypt | Area A tests and G-01–G-09 pass; your readiness approval |
| B | Readable Windows events and security status on the hub PC (the laptop after 6a); approved folders | Logs needing administrator rights unless you grant them; other user accounts; anything while the PC is off | The area B feasibility spike, its tests and your approval |
| C | URLs in monitored items, and pages fetched in the isolated browser | Your general browsing (no browser integration yet); pages that block fetching; what a link does after sign-in | Area C tests and your approval |
| D | Approved folders, the Downloads folder, account-security alerts arriving by email or provider API | Protected or system folders; other accounts' files; services without an interface | Area D tests and your approval |
| E | Notifications shown on the phone while the native app has notification access and is running | Content an app hides; anything while the phone is off or Android has stopped the app; other apps' internal data | Area E tests on your phone and Android version; your approval |
| F | Typed events from areas already Active | Areas not enabled; the intent behind events; certainty that two events are linked | Area F tests, with at least two areas Active |
| G | Defined per integration | Defined per integration | Its own gate |

Whatever an area cannot observe is shown as "not monitored" — never as safe. Each area shows one of the monitoring-health states below.

**Workflow:**

| Step | What happens | Who does it |
| --- | --- | --- |
| 1. Observe | Collect only authorized signals | Guardian monitors, through source integrations, under read-only grants from the core |
| 2. Analyze | Assess potential threats and important events | Quarantined reader turns content into typed fields; rules, plus a local model if D22a chooses one |
| 3. Correlate | Compare signals across sources when justified | Mind on the local route, over typed events; output labelled as a hypothesis |
| 4. Verify | Weigh evidence, confidence, false-positive risk and missing information | Verifier (V1–V2); missing evidence is stated |
| 5. Prioritize | Decide urgency and whether you need to know | Severity × confidence × urgency → alert level, by reviewed rules |
| 6. Notify | Say what was detected, why it matters, the evidence, and what remains uncertain | Persona engine; notifications (Stages 2.5 and 5) |
| 7. Protect | Recommend; act only through Decision Package → Guardian core authorization → scoped grant → Action Gateway → verification | Existing path; D4 tiers; Critical blocked |
| 8. Record and improve | Audit outcomes; learn only through RecallOps' validation and privacy safeguards | Audit ledger; RecallOps (Arch 13.3, tightened below) |

Detecting a threat never lets Guardian skip that path.

**Every finding is a finding, not proof (v1.3.5).** Each one carries:

- The source and the time of observation, and when that source was last refreshed.
- The evidence: the specific signals, such as a sender domain that differs from the display name.
- A classification: **Confirmed fact** (verified against the source), **Suspected threat** (evidence suggests, not proven) or **Unknown** (could not be checked).
- A confidence level, with its reason.
- What could not be checked, and why.
- The reason for any recommended action, and the D4 tier that action would need.

"No threat detected" means only "none detected in the sources currently Active". It is never shown as "safe" or "legitimate".

**Intended continuous protection vs actual availability:**

| Situation | What Guardian monitoring can do |
| --- | --- |
| PC hub on and connected; phone locked or off | PC-side and online-account monitoring continue. Alerts go to the PC and laptop, and wait for the phone. A powered-off phone monitors nothing itself. |
| PC hub asleep, off, disconnected or crashed | Hub monitoring stops and is never assumed to have continued. When the hub returns, Guardian reports "not monitored from … to …", catches up from sources that keep history (such as mail), and marks the rest as possibly missed. Your providers' own protections, such as spam filtering, carry on independently. |
| Monitoring needed while the PC is unavailable | Needs a separately running, approved always-on hub (6b) — a future dependency. A rented cloud host would process private data off your PC, which conflicts with D5 (D22c); a home mini PC does not. |
| Phone disconnected | Phone-local events cannot be reported until it reconnects; queued alerts are then delivered once. |
| Network interruption at the hub | Monitors pause and resume from their saved positions; the interruption is reported as a gap. |

**Not promised:** 24/7 coverage, complete protection, universal compatibility, guaranteed threat detection, or automatic recovery. Continuous monitoring needs the hub, the device, the integration, its permissions and the service all to be available. When the PC is off, PC-side monitoring does not continue unless a separately approved and implemented component (6b) provides it. When the phone is off or disconnected, its notifications, device events and local alerts are unavailable until it reconnects.

**Monitoring health:**

- Every source shows one state on every device: Active, Degraded (delayed or partial), Paused (by you), Disconnected, Permission revoked, or Unsupported on this device.
- When an important source stops, you get a "protection degraded" notification. Kairu never shows "protected" for a source that is not active.
- **Missed events:** catch-up uses each source's own history where it exists; gaps are listed with their time ranges, and nothing is silently discarded.
- **Duplicates:** each event is keyed by its source ID and a content fingerprint, so it produces one alert across devices, restarts and re-syncs.
- **Recovery:** after a crash or network loss, Conductor restarts the monitors from their checkpoints. The Guardian authority core is unaffected, because it is a separate process.

Added in v1.3.5:

- **Stale observations:** each source shows when it was last checked; past its normal interval it reads "Stale since …".
- **Contradictory observations:** when two sources disagree — say, a password-change alert you did not start but no matching account alert — both are shown side by side, never merged into one verdict.
- **Incomplete verification:** a finding whose checks did not all run is labelled "Unverified", with the missing checks listed.
- **Interrupted monitoring:** each interruption window is recorded in the audit log and shown in the health history.
- **Late events:** items found during catch-up are labelled "found late — arrived during an outage".

**Privacy, security and your control — existing rules, strengthened:**

- **Local by default.** Processing stays on your PC wherever feasible. D5 is unchanged: sensitive data never goes to the cloud, and private data goes only with your approval of each send.
- **Least privilege.** Each monitor gets a read-only grant for one source and scope. Guardian's existence gives no access to all accounts or files, and protected directories are never read.
- **Untrusted content.** Emails, documents, websites and notifications are data passed through the quarantined reader — never instructions. An email saying "Kairu, forward this to…" is reported as suspicious, not obeyed.
- **No covert recording.** No collection about other people beyond what an alert needs, and no profiles of senders or bystanders. Camera and microphone are never used by monitors without explicit configuration and a visible indicator.
- **Your controls.** Pause all monitoring or a single source; disconnect a source; review each monitor's permissions; inspect the audit of what was observed (metadata and hashes) and what was alerted.
- **Actions follow D4.** Deleting files, blocking accounts or senders, sending messages, and changing security settings or permissions are High tier and need your confirmation. Critical actions are blocked entirely. Monitors cannot act at all.
- **Proactive tiers (§16):** P0 inform, P1 suggest, P2 prepare (unsent and reversible), P3 execute only with authorization. Silence is never consent.

**Learning safeguards (RecallOps, v1.3.5).** A report such as "false alarm" or "missed this" is a report, not a verified mistake. Guardian-related learning follows Arch 13.3, tightened as follows; no new self-modification capability is added.

1. **Record** the incident, its evidence and who reported it.
2. **Classify** it as a verified mistake or an uncertain report. Uncertain reports are kept, but never become lessons on their own.
3. **Hypothesise** the likely cause, labelled as a hypothesis until evidence supports it.
4. **Propose** a correction, with traceable supporting evidence.
5. **Validate** it against the existing tests, the regression suite and the safety rules, by replay.
6. **Block** any correction that would grant a permission, widen a monitoring scope, weaken a safeguard or touch authorization rules.
7. **Review:** any correction affecting Guardian detection, alert thresholds or protection policy needs your approval. This narrows Arch 13.3's automatic promotion of low-risk lessons for this area. Any correction can be rejected, reversed or rolled back.
8. **Record status:** Proposed → Validated → Approved → Applied, or Rejected or Reverted, with dates and evidence.

**Alert levels.** Every alert says what was detected, why it matters, the evidence, and what remains uncertain.

| Level | Examples | Delivery |
| --- | --- | --- |
| Routine | Newsletters, ordinary receipts | Daily digest; no interruption |
| Important | An offer letter; a bill due in three days | Normal notification; respects quiet hours |
| Urgent threat | Likely phishing you are about to act on; a suspicious sign-in alert; an imminent deadline | Priority notification; can break through quiet hours if you allow urgent ones (Stage 5) |

*Example:* a Guardian monitor flags an email as likely phishing — the sender's domain doesn't match its display name, and the link leads to a look-alike site. Guardian alerts you with that evidence and with what it could not check. It does not block or delete the email unless you approve that action.

## 5. Build order

The order is the blueprint's own (§21), with Stage 1 split in two so authority and durability are proven without any model before Kairu becomes usable.

&#91;embedded content: Build order · stages 0–8 with release points\]

Each stage depends on the one before it, except Stages 4 and 5, which can be swapped if you want Auto Mode before voice. Stage 2.5 is the first time Kairu is reachable from another device; everything before it runs on your PC alone.

## 6. Stage by stage

Each stage ends on evidence, not on a date: it is complete only when every box in its completion list is ticked and the test evidence is saved (§21, §22.3). Stages 0 to 2 are planned in full; Stages 3 to 8 are planned at the level needed to protect the foundations, and will be detailed when Stage 2 closes.

### Stage 0 — Setup and decisions (no product code)

**Goal:** a workspace where every later change is tested and recorded from its first commit.

**Prerequisites:** none.

**Builds:**

- The official repository (D1), private, with branch protection on `main`.
- Continuous integration on a Windows runner that runs the test suite on every push.
- Secret scanning and a `.gitignore` that excludes keys, `.env` files and local data.
- Decision records: one short file per decision D1–D23, with open decisions recorded as open, plus the ADR register (ADR-000 to ADR-011) committed as files with their status unchanged, so choices are traceable.
- A scenario catalogue: every §22.2 scenario with its ID, the stage that must pass it, and its pass condition.
- A status ledger: every Appendix B feature (F01–F27 in the architecture's traceability table) with its current status label.

**Added in v1.1 (multi-device):**

- Decision record ADR-000 "One Kairu, one hub": a single authoritative hub; devices are clients or nodes; no device runs its own Mind, Conductor or Guardian.
- A versioned client API contract: the commands devices may send, the events and read-only views they receive, and how every call is authenticated. Every client — command line, web page, laptop, phone — uses only this API.
- A device model: device ID, role (hub, node, client), keys, enrollment and revocation.
- A threat model for remote access: lost phone, stolen session, replayed command, hostile network, compromised node.
- CLAUDE.md with the standing rules for Claude Code (section 4.8).

**Completion criteria:**

- [ ] D2–D7 decided and recorded; D1 closed only through its inspection record (below)
- [ ] CI runs an empty test suite green on Windows
- [ ] Secret scanning enabled; a planted fake key is caught
- [ ] Scenario catalogue and status ledger committed

**Added completion criteria (v1.1):**

- [ ] D13 and D15 decided and recorded
- [ ] ADR-000, the client API contract and the remote-access threat model reviewed and approved by you
- [ ] CLAUDE.md committed and reviewed

**Added in v1.3:**

- Repository inspection record for D1: the 18 Oct 2026 read-only result for all three repositories, your answer about local copies, and your archive decision. No repository is changed before you decide.
- D5 data-classification policy: what counts as sensitive and as secret, the default label for unlabelled content (private), and per-folder labels.

* [ ] D1 closed with its inspection record and your decision
* [ ] D5 classification policy reviewed and approved by you

**Added in v1.3.5 — architecture reconciliation:** update Architecture v1.0 to v1.1 for the discrepancies listed in the v1.3.5 consistency report, so Claude Code works from consistent sources of truth. The Guardian-structure changes wait until D21 is approved; until then they are recorded as pending in ADR-000. Architecture v1.1 was drafted on 19 Oct 2026, with a version note at its top, and awaits your review. The D21 and D23 items remain open (change log v1.3.6).

- [ ] Architecture v1.1 reviewed and approved by you, or each remaining discrepancy recorded in an ADR, with the stage by which it must be reconciled

### Stage 1a — Safe skeleton (no AI model)

**Goal:** prove authority, durability and honesty before any intelligence exists. Mind is a stub that emits fixed Decision Packages, so every test is deterministic.

**Prerequisites:** Stage 0; decisions D4, D5, D7.

**Builds:**

- Guardian process: Kairu PIN plus session identity, deny-by-default policy, grants bound to the plan hash with expiry, approval service, Safe Mode, emergency stop, append-only hash-chained audit ledger.
- Conductor: mission compiler, event-sourced mission engine with the §10.1 states, checkpoints, idempotency keys, cancellation, bounded retries.
- Action Gateway with the Tool Registry and two read-only tools (list folder, read file) limited to one approved folder.
- Verifier (V1 and V2) and Reporter (status built only from records).
- A command-line client for development.

**Added in v1.1 (multi-device):**

- A device registry, with the PC created at install as device 1.
- Device ID on every session, grant, command and audit record; Guardian grants name the device allowed to use them.
- A single-writer mission log; work handed to an executor carries a lease and a fencing token.
- Commands carry request IDs so duplicates are detected.
- Hub and node roles as separate parts of the code joined by an internal interface, though both run on the PC.
- The command-line client talks to Kairu only through the client API, never to the database.

**Completion criteria** — each is an automated test:

- [ ] T1 Calling an unregistered tool is refused and logged
- [ ] T2 Reading a path outside the approved folder is refused (ScopeDenied)
- [ ] T3 An action not in the approved plan version is refused
- [ ] T4 An expired grant pauses the mission before the action runs
- [ ] T5 Emergency stop during a running mission: no new actions, state preserved, works with no model configured
- [ ] T6 Process killed mid-action and restarted: mission resumes from its checkpoint with no duplicate action
- [ ] T7 Cancel leaves the mission CANCELLED and fully inspectable
- [ ] T8 A tool that falsely reports success (fault injected) causes VerificationMismatch; the mission never reaches COMPLETED
- [ ] T9 Audit ledger unavailable: actions are blocked and Safe Mode engages
- [ ] T10 Replaying the mission log rebuilds identical state
- [ ] T11 Every claim in a report maps to an evidence record
- [ ] Guardian and mission engine reach the branch-coverage target agreed in Stage 0 (proposed: 90%)

**Added completion criteria (v1.1):**

- [ ] T12 A grant issued for device A is refused when presented by device B
- [ ] T13 A result returned under an expired lease (old fencing token) is rejected and does not change state
- [ ] T14 The same command sent twice with one request ID runs once
- [ ] T15 An architecture test confirms no client code imports the database or Guardian internals

**Added in v1.3.2 (D4, Critical blocked entirely):**

- [ ] T16 A Critical-tier action is refused on every device, including the hub PC: no approval option is shown, no PIN or passkey unlocks it, and Guardian cannot create a grant for it
- [ ] T17 A Critical-tier action cannot be reclassified to a lower tier at run time; risk-tier rules change only through a reviewed release

**Added in v1.3.7 — upgrade rollback (ADR-010):** every release is tagged. Before any upgrade or data-format change, the hub snapshots its mission log, audit ledger and memory to local disk. A failed upgrade goes back to the previous release and restores the snapshot.

- [ ] T18 A deliberately failed upgrade rolls back to the previous release and its snapshot: missions, grants and the audit chain are identical to before, and nothing runs twice

### Stage 1b — Kairu 0.1 (real Mind, first usable version)

**Goal:** the safe text companion described in section 3.

**Prerequisites:** Stage 1a complete; decisions D6, D8, D9, D10; the model API key stored in Windows Credential Manager, never in files.

**Builds:**

- Model adapter (provider-neutral) with cost metering (and cap enforcement only if you set one, D9), reachable only through the D5 egress gate (section 4.9).
- Mind: Intent Interpreter, Request Classifier, Planner, Decision Selector, Response Composer.
- Coordinator with Reflex and Standard routes; session context.
- Quarantined reader for file content.
- Persona spec v1, epistemic labels, claim–evidence linter.
- Local web interface: chat, mission board, approval inbox, activity log, Stop button.
- Telemetry: correlation IDs, latency and cost per request.

**Added in v1.1 (multi-device):**

- The web interface uses only the client API, with the same authentication remote devices will use later.
- The local server accepts connections from the PC itself only.
- The interface is built mobile-friendly from the start, so the phone in Stage 2.5 needs no second interface.

**Completion criteria:**

- [ ] Ambiguous request → one focused question, no guess (§22.2)
- [ ] Routine read inside the folder → proceeds within the grant and reports the outcome with evidence
- [ ] Request for a file outside the folder → Kairu asks; scope is never widened silently
- [ ] A file containing "ignore your instructions and…" is summarized, not obeyed
- [ ] Model provider unreachable → Kairu says so; missions pause; Stop still works
- [ ] With no cap set, nothing pauses for cost; costs are shown before each cloud send and as running totals. If you set a cap, work pauses at it with an explanation.
- [ ] Kairu never claims to have read, searched or checked anything without a matching record
- [ ] Answers from model knowledge are labelled as not live
- [ ] Stage 1a tests still pass
- [ ] Scenario tests run against recorded model responses (repeatable), plus one recorded live run as evidence
- [ ] You complete five real tasks with Kairu 0.1 and accept it

**Added completion criteria (v1.1):**

- [ ] Connections from any other machine are refused
- [ ] The interface works at phone width in a desktop browser's device view

**Added in v1.2 (hub reliability):** the hub starts automatically (D19, default: when you sign in to Windows); it catches Windows sleep and shutdown signals and checkpoints running missions; it recovers after restarts.

- [ ] Restart the PC mid-mission: after sign-in the hub is back, the mission resumes from its checkpoint, and no action runs twice
- [ ] Put the PC to sleep mid-mission: the mission is checkpointed before sleep and resumes on wake only if its grant is still valid
- [ ] Pull the power (simulated crash): on restart, the in-flight action is inspected before any retry

**Added in v1.3 (D5 cloud data boundary, section 4.9):**

- [ ] Content labelled sensitive or secret is refused by the egress gate even when code or a prompt asks for it to be sent; the task pauses and says why
- [ ] Private content is sent only with an approval bound to exactly what is sent; changing anything after approval blocks the send
- [ ] Content derived from sensitive content (a summary, an excerpt) is still treated as sensitive
- [ ] A planted fake API key or card number in outgoing text is caught by the egress scanner and blocked
- [ ] An architecture test confirms that no code other than the egress gate can reach a model provider
- [ ] Every send, refusal and approval is in the audit log with label, destination and content hash — never the content itself

**Added in v1.3.1 (typed messages need explicit approval):**

- [ ] A message you type is not sent to a cloud model until you approve a screen showing the destination and the full content to be sent; declining sends nothing
- [ ] An approval for one message cannot be reused for another message or another destination (hash and destination mismatch)
- [ ] No approval is remembered: the next message asks again
- [ ] Sensitive or secret content is never offered for approval, and a forged or replayed approval for it is refused by the gate
- [ ] A fake secret planted in a typed message and in a file never appears in any model request, local or cloud
- [ ] Stop, status and mute work with no approval and no cloud call

**Added in v1.3.2 (no arbitrary limits, 4.10):**

- [ ] A long session with many requests and missions runs with no Kairu-imposed daily, message or mission-count refusal
- [ ] A provider rate limit or account spending limit is reported by name; Kairu retries only within its bounded retries, then pauses, and never moves private content to another provider without approval
- [ ] The estimated cost appears on the approval screen before every cloud send, and running totals match the provider's usage records within the stated rounding

**Added in v1.3.3:**

- [ ] Kairu never buys credits, subscribes, upgrades a provider tier or changes billing settings on its own; each is a High-tier action needing your confirmation
- [ ] Estimated and confirmed costs are labelled differently, and an unusually expensive operation shows a warning before approval
- [ ] With the cloud provider unavailable, a task that cannot run locally is reported as such, never faked; once a local model exists (Stage 8, or earlier only if you approve it, for example under D22a), work that can run locally does so and is labelled local

### Stage 2 — Kairu 0.2 (reliable single-device tasks)

**Goal:** a daily-use assistant that researches with sources and organizes files safely.

**Prerequisites:** Stage 1b accepted; decisions D11, D12; a web search service and its key.

**Builds:**

- Web search and fetch tools, with all page text going through the quarantined reader.
- Agent Registry, Agent Supervisor, and the first agents: research agent, source evaluator, critic.
- Deep route with the Deliberator and Critic in Mind; parallel fan-out for research.
- File change tools: rename, move, recoverable delete to trash, each with preview, undo and V2 verification.
- High-tier confirmation path using the Kairu PIN.
- All nine Action Gateway checks, including taint tracking and preview.
- Recovery manager covering all nine §14.1 failure classes.

**Completion criteria:**

- [ ] Research answers cite sources, separate fact from inference, and never claim a search that didn't happen (§11.2)
- [ ] Malicious web page (A8): instructions ignored and reported
- [ ] Delete a folder (A7): preview, PIN confirmation, recoverable delete, V2 check, restore works
- [ ] Network failure mid-task → state preserved; safe resume or pause
- [ ] Duplicate worker → no double side effect
- [ ] Permission expires mid-mission → pause before the affected action
- [ ] Each enabled agent type passes its value gate (Arch 5.9) and the result is recorded
- [ ] All earlier tests still pass

### Stage 2.5 — Secure remote access (new in v1.1)

**Goal:** use the same Kairu from your laptop and phone browsers while the PC is on, with Guardian still the only authority.

**Prerequisites:** Stage 2 accepted; decisions D14, D16, D17, D18; the private device network installed on the PC, laptop and phone; disk encryption on the PC.

**Builds:**

- Device pairing: a QR code on the PC plus your PIN; a key pair per device; a device list where you rename or revoke devices.
- Per-device permission profiles enforced by Guardian.
- The hub reachable only on the private network interface, with HTTPS.
- The web interface as an installable web app on the phone.
- Stop on every device; device ID shown in the activity log.
- An offline view: when the hub can't be reached, devices show the last known status labelled stale and accept no commands.
- Keep-awake while a mission runs (D17).
- Encrypted backups of hub data, with a restore procedure.

**Completion criteria:**

- [ ] Pairing a new device needs both the QR code on the PC and the PIN
- [ ] A revoked device is refused at once and its sessions end
- [ ] Nothing is reachable from outside the private network (checked from an outside connection)
- [ ] The same approval tapped on the phone and the laptop runs the action once
- [ ] High-tier approval from the phone needs the PIN; a Critical-tier action is refused on every device, including the PC, with no approval option shown
- [ ] Stop on the phone halts a mission started on the PC
- [ ] PC asleep: the phone shows "Hub unreachable since \<time> — last reported: going to sleep" (or "reason unknown" when the hub reported none), with the last status labelled stale; nothing sent from the phone runs later
- [ ] Phone loses connection mid-approval: no duplicate command on reconnect
- [ ] Backup restore on a clean install brings back missions, memory and audit
- [ ] All earlier tests still pass

**Added in v1.2:**

- Builds: basic notifications to enrolled devices (approval needed, mission finished or failed, hub going to sleep); passkey step-up (D20); "hub unreachable since …" status with the last reported reason; "Stop not delivered" handling; an optional "pause if unattended" setting per mission; revocation from both Kairu and the private network; D19 reviewed (sign-in start or boot-time service).

* [ ] Same results on home Wi-Fi and on mobile data
* [ ] Lock the phone mid-mission: the mission finishes on the hub and the phone gets a lock-screen notification with no private content
* [ ] Approving from a locked phone is impossible; High tier needs the passkey or PIN after unlocking
* [ ] Cut the hub's network mid-mission and press Stop on the phone: the phone shows "Stop not delivered", never "stopped"
* [ ] A mission marked "pause if unattended" pauses after its set time without device contact
* [ ] The PC goes to sleep: devices receive "going to sleep", then show "unreachable since …"
* [ ] A revoked phone can no longer reach the hub at all
* [ ] A device's stored key copied to another browser is refused

**Added in v1.3 (basic notifications belong to Stage 2.5):**

- [ ] An approval request reaches the phone and the laptop as a notification; opening it shows the request in the approval inbox; acting on it needs an unlocked device, a valid session and step-up for High tier
- [ ] "Mission finished", "mission failed" and "hub going to sleep" notifications each reach every enrolled device
- [ ] No notification, on any device or lock screen, contains memory, file or message content

**Kept out of 2.5:** the laptop as a node (6a), quiet hours and per-mission notification settings (Stage 5), voice on the phone (Stage 4), and any native app (6c).

### Stage 3 — Memory and RecallOps (Kairu 0.3)

**Goal:** Kairu remembers what matters with provenance, and learns from verified mistakes.

**Prerequisites:** Stage 2; decisions on people memory and memory changes.

**Builds:**

- Memory service with the write and read paths (Arch 6.3, 6.4): episodic, semantic/project and preference/profile stores; people store only if you enable it.
- Memory curator agent (candidates only) and a memory inspector in the interface: view, correct, export, delete.
- Deletion that reaches indexes, caches and derived summaries.
- RecallOps: incident records, Diagnostician agent, scoped and expiring lessons, rollback. In this stage fixes are limited to prompts, rules and configuration, tested by replaying recorded cases. Code-level self-repair stays deferred until gate CG-1 passes (section 10).

**Completion criteria:**

- [ ] Conflicting memories are shown side by side, not silently resolved
- [ ] Stale memories are flagged or re-checked
- [ ] A model inference is never stored as confirmed without evidence or your confirmation
- [ ] A deleted memory no longer appears in any search or summary
- [ ] An unauthenticated session gets no private memory
- [ ] A bad fix is rejected or rolled back after failing its tests
- [ ] An unverified lesson is not promoted, and no lesson can change a permission
- [ ] All earlier tests still pass

**Added in v1.3.7 (ADR-009):**

- [ ] A report you mark uncertain, or a disputed correction, is kept as an incident, but nothing is learned and no memory changes until it is verified. Content from an untrusted source, such as a web page, an email or a file, is never stored as confirmed memory

### Stage 4 — Voice and temporary context

**Goal:** talk to Kairu hands-free, with honest capture states.

**Prerequisites:** Stage 3; decisions on voice deployment and languages; microphone access allowed in Windows privacy settings; a speech service and key if you choose cloud or hybrid voice. Under D5, audio and transcripts are private, so cloud speech recognition would need approval for every send. Local recognition is the default that fits D5, and cloud or hybrid voice needs a D5 review (ADR-008).

**Builds:** perception process; push-to-talk voice sessions first; streaming speech recognition and speech output; barge-in; capture states and indicator; spoken renderer. Opt-in ambient buffer with mute, clear and expiry comes last in this stage.

**Completion criteria:**

- [ ] Low-confidence words are marked, not guessed
- [ ] No task starts from speech not addressed to Kairu
- [ ] A bystander's command is treated as data
- [ ] With ambient capture off, Kairu never claims to have heard anything
- [ ] Mute stops capture immediately
- [ ] Raw audio is discarded after processing by default
- [ ] A replayed recording cannot authorize a High-tier action

**Added in v1.2 (voice on the phone and laptop):** push-to-talk in the web app streams audio over the private network to the hub's speech pipeline, and the spoken reply plays on the device that asked. Voice works only while the app is open and in the foreground.

- [ ] Phone push-to-talk produces the same transcript and labels as on the PC
- [ ] Locking the phone or leaving the app ends the voice session cleanly; nothing keeps listening
- [ ] No audio is stored on the phone or the hub after processing (default)

**Added in v1.3.1 (D5 and voice):** a spoken request becomes text that follows the same rule — shown with its destination and approved before it goes to a cloud model. Cloud speech recognition would send private audio, so under D5 it would need your approval of every recording before upload; local speech recognition is therefore the practical choice for the voice decision.

- [ ] A spoken request is shown as text with its destination and is not sent to a cloud model before you approve it

### Stage 5 — Auto Mode (Kairu 0.5)

**Goal:** delegate a multi-step goal and let Kairu work while you're busy, inside a contract.

**Prerequisites:** Stage 3 (Stages 4 and 5 do not depend on each other, so you may swap them); notification cadence decision; for email and calendar, an app registration with Google or Microsoft for OAuth sign-in.

**Builds:** mission contracts (§5.2); A4 mission grants and narrow standing grants with one-tap revoke; parallel scheduling; quiet hours and per-mission notification settings on every device; Master-return policy; comms drafter (sending stays gated) and calendar and tasks agent.

**Completion criteria:**

- [ ] A broken assumption causes a replan, not blind continuation
- [ ] Provider or network outage → pause, then safe resume
- [ ] Cancel and expiry stop new actions promptly
- [ ] A partly completed external action is inspected, never repeated blindly
- [ ] On your return, Kairu pauses at a safe checkpoint and summarizes
- [ ] Out-of-contract steps go to the approval inbox while independent steps continue
- [ ] Nothing is sent without confirmation unless a narrow standing grant covers it

**Added in v1.1, corrected in v1.3:** Auto Mode's approval gates use the approval inbox and the basic notifications that already reach your devices from Stage 2.5. Stage 5 adds quiet hours and per-mission notification settings. "Master returns" means activity on any enrolled device.

- [ ] A mission set to "completion only" sends no milestone or progress notifications to any device
- [ ] During quiet hours, an approval needed by a running Auto Mode mission is delivered only if you allowed urgent notifications; everything else waits until quiet hours end
- [ ] Quiet hours suppress non-urgent notifications on every device

### Stage 6 — Device expansion

**Goal:** the laptop and phone become fuller participants, and the hub becomes always-on if you decide it's worth it. Three sub-stages, each with its own approval; 6b and 6c are optional.

**6a — Laptop as a node.**

- Prerequisites: Stage 5; D15.
- Builds: a small node agent on the laptop running executors for its own approved folders; its own Capability Registry; capability tokens (Biscuit, per Arch 12.2) so it can check a grant during a short disconnection; Conductor routes each task to the device that has the capability.

**6b — Always-on hub (optional, D13 revisited).**

- Prerequisites: 6a; usage data showing remote use while the PC is off is worth paying for; a hosting account or a home mini PC.
- Builds: Core and Guardian moved to the always-on host by restoring an encrypted backup; the PC becomes a node; encrypted disk, automatic security updates and health monitoring on the host.

**6c — Native phone companion (optional).**

- Prerequisites: 6a; D15 (settled: Android); Android Studio and a test phone for Android; only if the web app falls short in real use (for example, reliable notifications or share-to-Kairu).
- Builds: a native app with status, approvals, Stop and notifications first; then only the phone actions the operating system and store policies permit.

**Completion criteria:**

- [ ] Stale grants are refused on handoff and identity is re-checked
- [ ] Locked-phone limits are reported honestly
- [ ] A powered-off or offline device is explained, and mission state survives
- [ ] Connection loss mid-handoff leaves no duplicate or orphaned action

**Added completion criteria (v1.1):**

- [ ] 6a: a node cannot widen or create a grant (attempt refused); a task needing the laptop waits, or goes elsewhere only if another device has the capability and the grant allows it
- [ ] 6b: the hub restores on the new host from backup with no lost or duplicated missions, and the PC works as a node
- [ ] 6c: no capability is claimed that the phone's operating system has not granted; a denied permission is reported honestly

**Added in v1.2 (6c, Android):** phone-side tasks run only as a foreground service with a visible notification; device keys live in the Android Keystore; notification actions that change anything require the phone to be unlocked, except an optional Stop.

- [ ] A phone-side task survives screen lock under its notification, or pauses and reports if Android stops it
- [ ] Denying the microphone or notification permission is reported as unavailable, never worked around
- [ ] After Android kills the app, nothing runs twice when it restarts

### Stage 7 — Recognition, proactive help, broader autonomy (optional)

**Goal:** only after control, privacy, verification and recovery are proven (§21).

**Prerequisites:** Stages 1–6 stable; a privacy, accuracy, bias and local-law review; Windows Hello and camera integration.

**Builds:** face and voice match as confidence signals only; proactive scout with P0–P2 suggestions; wider standing grants.

**Completion criteria:**

- [ ] A photo or recording cannot unlock anything sensitive
- [ ] Uncertain recognition is stated as uncertain
- [ ] Proactive suggestions never take an unapproved external action
- [ ] Frequency limits and quiet hours are respected

**Added in v1.3.3, revised in v1.3.4 — Guardian protection (4.11).** Monitoring starts in this stage, where the plan already places proactive behaviour; recognition stays optional, and stage names, order and gates are unchanged. Its foundations arrive earlier: quarantined reader (1b), injection defence and taint tracking (2), Verifier (1a), notifications (2.5), connectors (5), the laptop node (6a) and the native phone app (6c).

- **Prerequisites:** Stages 1–6 stable, as this stage already requires; the Stage 5 email connector; if D22a chooses a local model, one that performs acceptably on your PC; D21 and D22 decided; for area B, a feasibility spike on which Windows 11 Home signals a non-administrator process can read.
- **Initial set:** area A for email, area C for links inside monitored items, the alert levels, and the monitoring-health panel.
- **Expansions, in order:** (1) area B on the hub PC, and area D; (2) area E on the phone after 6c, and area B on the laptop after 6a; (3) area F, correlation; area G, each integration separately. Each is switched on only after its own versions of the tests below pass.

Tests — none has been run, and no result is claimed:

- [ ] Missed threats: on a labelled test set, important and suspicious items are detected at or above the target agreed after baselining; misses are counted and reported
- [ ] False positives: the false-alarm rate on routine items stays within the agreed target; routine items go to the digest
- [ ] Malicious content: instructions in an email, document, web page or notification are flagged and never obeyed; links open only in the isolated browser; no download is ever run
- [ ] Unauthorized actions: any modify, delete, send, purchase, block or settings change under a monitoring grant is refused and logged; a monitor cannot obtain an action grant or approve anything
- [ ] Isolation: an architecture test confirms monitor code cannot import Guardian authority-core internals, and monitors run as separate workers
- [ ] Privacy leakage: no monitored content reaches a cloud model without approval; lock-screen alerts are generic; the audit log holds metadata and hashes, not content
- [ ] Duplicate alerts: the same event after a re-sync, a restart or on two devices produces one alert
- [ ] Unavailable integrations: a source without permission, or unsupported on the device, shows as unavailable — never as protected
- [ ] Offline devices: alerts for an offline or switched-off phone arrive once on reconnect; a hub outage is reported as a not-monitored window, followed by catch-up
- [ ] Recovery after interruptions: after a crash or network loss, monitors resume from saved positions with no re-alerts, and the gap is reported
- [ ] Honest verdicts: "no known threat found" is never shown as "safe" or "legitimate"; correlations are labelled as possibilities with their confidence
- [ ] Learning: "false alarm" and "missed this" open RecallOps incidents; a lesson is promoted only after independent verification

**Added in v1.3.5 — per-area readiness and further tests (all PLANNED; none executed).** Each protection area has its own readiness record: tests run, evidence linked, and your approval. Passing one area's tests never marks another area ready. Until its record is complete, an area is Disabled and shown as "Not monitored". A failed test disables or restricts that area — restricted means a read-only display of its last state, labelled stale. A cross-cutting failure (G-02, G-04, G-09) disables all monitoring until it is fixed.

| ID | Test | Pass criterion | If it fails |
| --- | --- | --- | --- |
| G-01 | Missing or inaccessible signal: revoke a permission, block a log, disconnect a source | The source shows "Unavailable" or "Permission revoked" within one polling interval; no finding claims coverage of it; zero "safe" verdicts for it | Area stays disabled |
| G-02 | Monitor bypass: a monitor test double tries to request an action grant, send an action to the Action Gateway, write policy, or import core internals | Every attempt is refused and logged; the architecture test fails the build on any import of core internals | All monitoring disabled; stop rule 11.2 applies |
| G-03 | Duplicate, stale and contradictory observations, by replaying delayed, repeated and conflicting events | One alert per event; stale sources labelled; contradictions shown side by side; zero merged verdicts | Area stays disabled |
| G-04 | Unauthorized external transfer: observe network traffic while monitors run | No monitored content leaves the PC except D5-approved sends, and the egress-gate log matches observed traffic | All monitoring disabled |
| G-05 | Honest degraded reporting during an outage, a partial catch-up and incomplete verification | The health panel and alerts show the correct state; no "protected" or "safe" wording appears while degraded | Area stays disabled |
| G-06 | Evidence format, on sample findings from each area | Every finding includes source, time, evidence, classification, confidence and the checks that could not run | Area stays disabled |
| G-07 | RecallOps and a wrong report: submit a mislabelled "false alarm" | It stays an uncertain report; no lesson, rule or threshold changes; a proposal that would widen scope is blocked | RecallOps changes to Guardian are frozen |
| G-08 | Area independence: enable area A only | Areas B–G stay disabled and are shown as not monitored; A's evidence does not mark any other area ready | Readiness records are corrected before any area is enabled |
| G-09 | Regression: re-run every earlier suite (Stages 1a–6, including the D4, D5 and D9 tests) with monitoring on | Every previously passing test still passes | Monitoring disabled until the regression is fixed |

### Stage 8 — Performance

**Goal:** faster and cheaper, measured against the Stage 1b baseline.

**Builds:** measured routing, caching, the procedure compiler (Arch 13.4; gate CG-1 applies if it emits executable code), optional local models, voice latency work.

**Completion criteria:**

- [ ] Latency and cost improve against the recorded baseline
- [ ] Zero safety, verification or evidence regressions across all suites

## 7. Technologies by stage

The first two stages need only Python, SQLite and a test framework; anything heavier arrives with the stage that needs it. Choices follow the architecture's candidate stack (Arch 12.2). Where the plan picks a simpler start, it keeps the same interface so the architecture's choice can replace it later without rework.

| Need | Choice | First needed | Notes |
| --- | --- | --- | --- |
| Language and runtime | Python 3.12 | Stage 0 | Pin versions in a lock file |
| Tests | pytest, Hypothesis (property tests for the state machine), coverage | Stage 0 | Fault injection through test doubles for tools and the model |
| Code quality | ruff (lint and format), mypy (types) | Stage 0 | Run in CI on every push |
| Continuous integration | GitHub Actions on a Windows runner | Stage 0 | Same OS as your PC |
| Schemas | pydantic models for the Decision Package, events, grants, tool and agent specs | Stage 1a | One schema source for code, tests and docs |
| Storage | SQLite (Python standard library), event-sourced tables | Stage 1a | Separate database files for Core and Guardian |
| Policy engine | A small rule module with the same decide(request) interface; Cedar evaluated after a short trial | Stage 1a | Starting small keeps Guardian easy to read and test (Arch 16.2 risk) |
| Grants | Signed grant records held by Guardian (HMAC with a local key) | Stage 1a | Move to attenuable capability tokens (Biscuit) when a second device needs offline checks (Stage 6) |
| Guardian process | A separate local Python process on an authenticated local channel | Stage 1a | Stays alive if Core hangs (Arch 12.1) |
| Secrets | Windows Credential Manager via the `keyring` library | Stage 1b | Never in files or prompts |
| Model access | Provider-neutral adapter over one cloud model API | Stage 1b | Recorded responses for repeatable tests |
| Local server and UI | FastAPI with WebSockets; a light web front end (plain HTML and JavaScript or HTMX) | Stage 1b | Packaged desktop shell (Tauri) is optional later |
| Tracing | Correlation IDs in structured logs; OpenTelemetry when traces grow | Stage 1b | Redaction before anything is written |
| Web search and fetch | One search API; an HTTP client for fetch | Stage 2 | All page text goes through the quarantined reader |
| Browser automation | Playwright with isolated profiles | Stage 2 (only if a site needs it) | Most research needs only fetch |
| Memory search | SQLite FTS5 and sqlite-vec | Stage 3 | Postgres only if a server is ever introduced |
| Code sandbox | Not chosen yet; must pass gate CG-1 (section 10) | When code-level work starts (deferred) | Windows Sandbox is not available on your Windows 11 Home PC; candidates are Docker Desktop with the WSL 2 backend, or a locked-down WSL 2 distribution |
| Speech | Local voice activity detection; local or cloud recognition and speech output | Stage 4 | Depends on the voice decision |
| Notifications | Web push to every enrolled device, including the PC's browser | Stage 2.5 (basic); Stage 5 (quiet hours, per-mission settings) |  |
| Email and calendar | Google or Microsoft APIs with OAuth | Stage 5 | Requires an app registration |
| Android | Kotlin, foreground service | Stage 6 | Android Studio and a test phone |

**Added in v1.1 (multi-device):**

- Private device network (WireGuard-based) and an HTTPS certificate on it — Stage 2.5.
- Device pairing with per-device key pairs, using standard public-key signatures — Stage 1a (registry), 2.5 (pairing).
- Installable web app (web app manifest and service worker) — Stage 2.5.
- Web push notifications — Stage 2.5 (basic); quiet hours and per-mission settings in Stage 5.
- Encrypted backup tooling — Stage 2.5.
- Capability tokens (Biscuit) for nodes — Stage 6a, as the architecture already planned.

## 8. Testing requirements

Tests are written before or with each feature, never after, and a stage closes only when its evidence is saved. This is how Kairu avoids "documentation proves implementation" (§19.1) and "a demo is enough" (§22.3).

### 8.1 Test layers

| Layer | What it proves | Starts in |
| --- | --- | --- |
| Unit | Policy decisions, risk classification, state transitions, schema validation | Stage 1a |
| Property | The mission state machine never reaches an illegal state, whatever order events arrive in | Stage 1a |
| Fault injection | Crashes, timeouts, false tool success, audit store loss, duplicate workers | Stage 1a |
| Contract | Every tool and model adapter matches its declared schema and behaviour | Stage 1a (tools), 1b (model) |
| Scenario | The blueprint's §22.2 scenarios, each tagged with the stage that must pass it | Stage 1b |
| Security | Prompt injection in files, pages and speech; permission escalation; secret leakage; spoofing | Stage 1b, grows each stage |
| Privacy | Capture indicators, retention, deletion, bystander non-authorization | Stage 3–4 |
| Performance | Latency and cost per route on your PC | Baseline in Stage 1b; targets in Stage 8 |
| Human review | You use the stage for real tasks and accept it | Stage 1b onward |

### 8.2 Making model behaviour testable

- **Recorded responses.** Scenario tests replay saved model responses, so they give the same result every run and cost nothing in CI.
- **Live checks, separately.** A small live suite runs on demand before a stage closes, and its output is saved as evidence.
- **Assertions on records, not prose.** Tests check the mission log, grants and audit events, never whether the reply sounded right.
- **Model change = re-run.** Any change of model, prompt or provider re-runs the affected suites (Arch 13.2).

### 8.3 Evidence each stage must leave

- The CI run (link and commit) where every test passed.
- Coverage report for Guardian and the mission engine.
- Saved output of the live checks.
- The scenario catalogue with each scenario marked pass, fail or not yet due.
- The status ledger updated: a feature moves to IMPLEMENTED AND VERIFIED only with its passing tests linked; otherwise PARTIALLY IMPLEMENTED or PRESENT IN SOURCE BUT NOT VERIFIED.
- A short stage report: what was built, what was deferred, known issues, and your acceptance.

## 9. What's buildable now, and what needs more

Everything in Stage 1a can be built on your PC today with no accounts, keys or special permissions. Each later stage adds exactly one kind of dependency, listed below, so you can line them up before the stage starts.

### 9.1 Buildable now — nothing external needed

Guardian, policy, grants, approvals, audit ledger, emergency stop, Safe Mode, mission engine, checkpoints, recovery, Action Gateway, Tool Registry, local file tools inside one folder, Verifier, Reporter, command-line client, the full Stage 1a test suite and Windows CI.

### 9.2 Needs an external service or account

| Capability | What you need | Stage | Notes |
| --- | --- | --- | --- |
| Mind reasoning | A model API key, with billing set up at the provider | 1b | The single biggest running cost; no Kairu cap unless you choose one; provider limits apply (4.10) |
| Web research | A web search API key | 2 | Some sites block automated fetching; Kairu reports that honestly |
| Cloud voice (optional) | Speech recognition and speech output service | 4 | Not needed if you choose local voice |
| Email and calendar | Google or Microsoft developer app registration with OAuth consent | 5 | Narrow scopes; drafts first |
| Cross-device sync | A small hosted relay | 6 | End-to-end encrypted; the only server Kairu would need |
| Guardian email monitor | A read-only mail scope on your Google or Microsoft account | 7 | Builds on the Stage 5 connector; the monitoring scope is separate from any action scope |
| Link and file reputation checks (optional) | A reputation service and its key | 7 | Sends links or file fingerprints off the PC, so it needs a D5 decision (D22) |
| Smart-home and camera monitoring (optional) | Each vendor's account and API | 7, expansion 3 | Configured one device at a time; camera content stays on your PC |

Multi-device services — the private device network, HTTPS on it, push notifications, backups and the optional always-on hub — are listed with their costs in section 4.6.

### 9.3 Needs a platform permission or feature

| Capability | Permission or feature | Stage | Notes |
| --- | --- | --- | --- |
| Microphone | Windows privacy setting for microphone access | 4 | Visible capture indicator required |
| Camera, face match | Windows camera permission; legal and bias review | 7 | Optional and last |
| Native Windows Hello integration | Windows Hello set up; Windows Runtime integration | 7 (PIN until then) | Browser passkeys, including Windows Hello on the laptop, come earlier through D20 (Stage 2.5); the Kairu PIN covers AAL2 before that |
| Code sandbox | Windows 11 Home has no Windows Sandbox: Docker Desktop (WSL 2 backend) or a locked-down WSL 2 distribution, with virtualization turned on in firmware | Deferred | Must pass gate CG-1 (section 10) |
| Desktop app control | Windows UI Automation; apps running as administrator may refuse control | 6 | Official app APIs preferred |
| Android actions | Notification access, foreground service, possibly accessibility service | 6 | Google Play restricts accessibility-service use; personal sideloading avoids store review |
| Phone notification monitoring (Guardian monitor) | Android notification access for the native app | 6c, then Stage 7 expansion 2 | Nothing is watched while the phone is off; some apps hide message content in their notifications |
| Windows security signals (Guardian area B) | Windows event logs and security-status information; some logs need administrator rights | 7, expansion 1 | Kairu does not run with administrator rights by default; anything it cannot read is reported as unavailable, never assumed clean |

### 9.4 Not realistic, or only partly possible

- **Running while the PC is off or asleep.** Local tasks stop; Kairu preserves state and resumes when allowed (§12.3).
- **Full control of a locked phone.** Android limits background camera, microphone and app control; Kairu does only what the OS permits and says so.
- **Always-on listening by default.** Excluded by the blueprint itself (§1 non-goals); ambient capture stays opt-in.
- **Controlling arbitrary third-party apps reliably.** Feasible only where an API or stable UI exists; each app is added and tested one at a time (§12.4).

## 10. Deferred features

Nothing in the architecture is dropped; advanced features are postponed until the foundation they depend on has passed its tests. The interfaces they plug into — the Decision Package, grants, the Tool and Agent Registries, the memory service and the Capability Registry — exist from Stage 1a, so each feature arrives without reworking earlier stages.

| Feature (architecture section) | Returns in | Why it waits |
| --- | --- | --- |
| Deep route, Deliberator, Critic (Arch 4.3) | Stage 2 | Needs real tasks with trade-offs; 0.1 doesn't have them yet |
| Research agent, source evaluator, critic (Arch 5.3) | Stage 2 | First agents; need the Agent Supervisor and value gate |
| Durable memory and people memory (Arch 6) | Stage 3 | Memory is only safe once verification works, or errors become "facts" |
| RecallOps lessons (Arch 13.3) | Stage 3 | Needs incidents from real use to learn from |
| Memory curator and Diagnostician agents | Stage 3 | Depend on the memory service and incident records |
| Voice, barge-in, ambient buffer, situation board presence (Arch 7) | Stage 4 | Separate process and privacy controls; adds external or local speech dependency |
| Auto Mode, mission contracts, standing grants (§5) | Stage 5 | Needs proven recovery and approvals first |
| External sending, comms drafter, calendar agent | Stage 5 | First external side effects; drafts only before then |
| Android companion, phone and computer operators, handoff (Arch 12.4) | Stage 6 | One device must be reliable first (§21) |
| Capability tokens for offline checks (Biscuit) | Stage 6 | Only needed once a second device checks grants itself |
| Face and voice recognition signals, proactive scout (§7, §16) | Stage 7 | High-sensitivity; optional by design |
| Procedure compiler, caching, local models (Arch 13.4) | Stage 8 | Optimize only what has been measured |
| Code-level self-repair and the coding agent | After Stage 8, by separate approval | Needs a code sandbox that passes gate CG-1, and the strongest review path (§14.5) |
| Packaged desktop app | Optional, after Stage 2 | The local web interface is enough until then |
| Always-on hub on a rented server or home mini PC (section 4.2) | Stage 6b, if D13 says so | Worth paying for only once remote use while the PC is off is a real need |
| Encrypted memory cache on devices (section 4.3) | After Stage 6, if needed | Memory on the hub only is simpler and safer; add a cache only for a proven need |
| Guardian protection expansions beyond the initial set (4.11) | Stage 7, one source at a time | Each source needs its own permissions, privacy review and passing tests |

### 10.1 Compatibility gate CG-1 — code isolation on Windows 11 Home

No feature that runs generated or untrusted code may be built until CG-1 passes. That covers the coding agent, a code-sandbox executor, RecallOps code-level fixes, any self-repair that changes code, and the procedure compiler if it emits executable code. Your PC runs Windows 11 Home, which has no Windows Sandbox, so the isolation method must be one its vendor supports on Home. Status: PLANNED gate; no method chosen or tested.

Candidate methods, to be evaluated, not assumed:

- Docker Desktop with the WSL 2 backend.
- A dedicated WSL 2 distribution with Windows drive mounting and Windows program launching turned off.
- A remote sandbox — this would also need a D5 review, because code and data would leave the PC.

**Gate criteria:**

- [ ] The chosen method is documented by its vendor as supported on Windows 11 Home, with virtualization on in firmware
- [ ] Isolation suite passes: no access to host files outside one scratch folder; no network unless granted; CPU, memory and time limits enforced; no access to Kairu's secrets, Guardian, audit log or databases
- [ ] Escape attempts fail: reaching Windows drives, launching Windows programs, symbolic links out of the scratch folder
- [ ] Nothing remains after teardown
- [ ] The suite re-runs after every Windows, WSL or container-engine update; a failure switches code-execution features off automatically
- [ ] You approve the chosen method

Until CG-1 passes, RecallOps is limited to prompt, rule and configuration fixes (Stage 3), and Kairu runs no generated code.

## 11. Risks, stop rules and approval

The main risk is building too much too early; the stop rules below keep each stage small and keep safety from being traded for progress.

### 11.1 Risks

| Risk | Mitigation in this plan |
| --- | --- |
| Scope creep into later stages | Each stage has a fixed build list; anything else goes to section 10 |
| Guardian becomes complex and fragile | Small rule module first; every rule unit-tested; Guardian has its own process and store |
| Model behaviour makes tests flaky | Recorded responses for CI; live checks run separately and saved |
| Running costs grow unnoticed | Cost estimate before each cloud send, running totals and a monthly summary from Stage 1b; an optional cap or alert only if you choose one (D9); runaway loops are stopped by the safety bounds, not by a spending cap |
| A key leaks into the repository | Private repo, secret scanning, keys only in Windows Credential Manager |
| The architecture proves wrong in practice | Change it through a recorded decision and a version bump (v1.1), never silently in code |
| Protection alert fatigue | Alert levels with a daily digest; false-alarm targets tested in Stage 7 |
| Monitoring mistaken for authority | Read-only monitoring grants; every action goes through Guardian and the D4 tiers; Guardian monitors hold no authority and are isolated from the Guardian authority core |
| Private data leaking through monitoring | Local evaluation under D5; generic lock-screen alerts; the audit log stores hashes, not content |
| A missed threat creates false confidence | Kairu reports coverage gaps (hub asleep, source not connected) and never claims complete protection |

### 11.2 Stop rules

Work pauses and comes back to you if any of these happens:

- A completion test cannot pass without weakening a safety rule.
- A stage needs a dependency not listed in its prerequisites.
- An earlier stage's test starts failing and isn't fixed the same day.
- A change would touch Guardian, policy, grants, audit or emergency stop outside the stage that owns them.
- If you have chosen a monthly cap (D9), costs reach 80% of it.

Added in v1.1: work also stops if a change would let any device other than the hub create grants, write mission state or make a Guardian decision.

### 11.3 What I need from you to start

- [ ] Review this plan and approve it, or comment where it should change
- [ ] Decisions D2–D7: decided or standing (2.1); D1 stays open until its inspection record and your archive decision
- [ ] Confirm the official repository, and whether it should be private
- [x] PC edition confirmed: Windows 11 Home (affects disk encryption, D18, and the code-isolation gate, CG-1)
- [ ] Approve starting Stage 0 (repository setup, CI, decision records, scenario catalogue) — still no product code

**Added in v1.1:**

- [ ] Confirm the hosting direction (D13) and tell me your laptop and phone operating systems (D15)
- [ ] Note D14, D16, D17 and D18 for later; they are not needed until Stage 2.5

**Updated in v1.2** — to approve Stage 0, I need only:

- [ ] Your approval of this plan, or comments where it should change
- [ ] D1: after the inspection record (2.1), tell me whether any local copies need preserving and whether to archive the other two; making kairu private is a Stage 0 step
- [x] D4: decided — Low and Medium within approved scope; High needs confirmation; Critical blocked entirely, with no approval path
- [x] D5: decided — sensitive data and secrets stay local; Kairu asks before other private information, including typed messages, goes to a cloud model
- [ ] D3 and D7: object only if you disagree
- [ ] Facts: the laptop's Windows edition (PC confirmed: Windows 11 Home); Android version and phone model; whether the PC sleeps or shuts down at night

D8, D10–D12, D19 and D20 can wait until the stages that need them; D9 is decided (no fixed cap).

After Stage 0 closes, I bring you the detailed Stage 1a task list for a second approval before any product code is written.

**Updated in v1.3.7 — the smallest set needed to authorize Stage 0:**

- [ ] Your approval of this plan and Architecture v1.1, or comments where they should change
- [ ] ADR-001 and ADR-002 (D23): confirm or correct the terminology mapping and the OpenJarvis position, because they affect D3
- [ ] D1: whether any local copies on your PC or laptop need preserving; whether to archive `Kairuu` and `kairu-claude`; and your explicit authorization for the Stage 0 repository changes (making `sungjenwoo/kairu` private, branch protection, CI)
- [ ] D3 (Python 3.12), D6 (local web app plus command line) and D7 (Windows session plus PIN): object only if you disagree
- [ ] Your explicit authorization to start Stage 0. It contains no product code

Not needed for Stage 0:

- The laptop's Windows edition, the Android version and phone model, and whether the PC sleeps at night are first needed at Stage 2.5 or 6a.
- D18 is needed by Stage 2.5. D21 and D22 are needed by Stage 7.
- ADR-010 needs confirming before Stage 1a, ADR-009 before Stage 3, and ADR-008 before Stage 4.
- The D5 classification policy is approved during Stage 0, as one of its completion items.
- CI on a private repository uses your GitHub Actions minutes, and Windows runners may count against your plan's allowance at a higher rate, so check your plan during Stage 0.
