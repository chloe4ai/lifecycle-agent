# Lifecycle Agent: time, leave and expenses that run themselves and show their working

**Chloe Tan** · Case study for Senior Product Manager, Lifecycle Management (Time) · December 2026

## 1. Summary

**Problem.** Every time-off request, timesheet and expense claim at Pebl is checked by hand against country rules that live mostly in local HR specialists' heads. Approvals are slow, operating cost grows with headcount, and employees cannot see what they are owed or why, so they open tickets. When a check is missed, the mistake lands on a real person's pay or leave.

**Bet.** Split the work in two. **Alfie** handles language: it understands the request, collects what is missing and explains the outcome. A versioned, country-aware **Policy Engine** handles the law: it calculates balances and limits the same way every time and cites the rule it used. The agent never makes a compliance decision on its own.

**First release (four weeks).** Time off (PTO, sick days, public holidays) and an overtime check before a timesheet is submitted, in seven pilot markets (France, Germany, Japan, China, Taiwan, Hong Kong and South Korea), launched in **shadow mode**: the engine proposes, a specialist approves, and we measure agreement before the agent acts alone.

**How we will know it worked.** Share of requests completed with **zero Pebl HR touches** (north star), median **time-to-approval**, and **zero compliance exceptions** as a hard guardrail.

## 2. The problem and who has it

| User | What they need | What hurts today |
|---|---|---|
| **EOR employee** | Clock hours, take time off, get reimbursed: fast and correctly | Cannot see how a balance was calculated; waits days; asks HR |
| **Client admin / manager** | Approve on business grounds without becoming a labor-law expert | Gets rule questions they cannot answer; no warning before a breach |
| **Pebl local HR specialist** | Spend time on the hard cases, not on re-checking routine ones | Verifies every routine request by hand |
| **Pebl legal / compliance** | Rules applied the same way everywhere, with complete records for regulators | Inconsistent decisions; an audit means digging through tickets |

**Why it is manual today.** The rules are rich and local. France has a 35-hour legal week with overtime premiums above it; a US employee may be FLSA-exempt and earn no overtime at all; in Japan, overtime beyond 8 hours a day or 40 a week needs an Article 36 agreement and is generally capped at 45 hours a month and 360 a year. Leave is the same: France accrues 2.5 working days a month, the UK grants 5.6 weeks, Japan requires employers to make sure staff take at least five days a year, and in China statutory annual leave depends on *cumulative* years of work, including previous employers. Asia adds more shapes: overtime is capped at 36 hours a month in China and 46 in Taiwan, South Korea caps the working week at 52 hours, and annual leave grows with length of service in Taiwan, Hong Kong and South Korea.

**Pebl serves two kinds of clients.** Some want a fully self-serve product; others pay for white-glove service and expect a person on every case. The design has to work for both without two codebases.

**Assumptions to validate in week 1** (ticket and workflow data):

- **A1.** Most lifecycle volume is routine (time off, balance questions, holidays). Statutory leave is low volume and high risk.
- **A2.** Most specialist time on routine requests goes to *verification*, not judgment: the answer follows from rules plus records.
- **A3.** Employees open tickets mainly because they cannot see the calculation, not because they disagree with it.
- **A4.** Alfie already answers most questions and completes some tasks: Pebl reports 83.5% of support tickets resolved without a person and time-off tickets down 18% (June 2026). What it lacks for time and leave is a deterministic, country-by-country source of truth to call, so it can complete more requests with compliance certainty instead of handing them to a person.
- **A5.** Specialists agree with *each other* on routine cases. If two specialists disagree on 3% of the same cases, any agent gate tighter than that measures noise. Week 1 double-reviews a sample to set that baseline.

## 3. Strategy: five principles

1. **AI for language, rules for law.** The language model extracts intent, dates and documents and writes the explanation. Balances, limits and eligibility come only from the Policy Engine. If the engine cannot decide, the request goes to a person, never to a guess.
2. **Every answer shows its working.** Each outcome carries the calculation, the rule, its version and its effective date. Employees see what they are owed and why; auditors see the same record.
3. **Route by risk, not by country.** Four tiers: *auto-complete* (rule-certain, low impact), *client approval* (a business decision), *specialist review* (edge cases, low confidence) and *legal review* (statutory leave, disputes).
4. **One engine, two service models.** Each client sets an autonomy level per request type. A self-serve client lets rule-certain requests complete on their own; a white-glove client routes them to a named specialist, who confirms with one click. The rules and the record are identical; only who is in the loop changes.
5. **Earn autonomy.** Each request type in each market starts in shadow mode. It graduates to auto-complete only with zero unexplained disagreements on at least 600 shadow cases (by the rule of three, that bounds the error rate below 0.5% at 95% confidence; 300 clean cases only proves below 1%) and a 100% pass on legal's golden test set. Disagreements are adjudicated, not just counted, and a share of cases is decided blind so specialists are not anchored by the engine's proposal. After graduation, 5% of completions are still audited, and any compliance exception sends the type back.

## 4. Where to start, and what waits

| Area | Volume | Effort per item | Compliance risk | Build or partner | When |
|---|---|---|---|---|---|
| **Time off** (PTO, sick, holidays) | High | Medium | Medium | Build: core to "what am I owed" | **MVP** |
| **Overtime check** on timesheets | Medium | High | High (France, Japan, South Korea, Taiwan) | Build: prevention beats correction | **MVP, warn only** |
| **Statutory leave** (maternity, medical) | Low | Very high | Very high | Build intake and checklist; people decide | Phase 2, assisted |
| **Expenses** (VAT/GST, meal caps, mileage) | Medium | Medium | Medium | Partner for receipt capture; build the policy check | Phase 3 |

**Why this order.** Time off gives the largest automation gain at the lowest risk, and it builds the Policy Engine every later phase reuses. Overtime ships as a warning *before* submission, because stopping a breach is cheaper than fixing payroll afterwards. Statutory leave is where errors hurt people most, so the agent prepares the case and a specialist decides. Expenses come last: receipt capture is a solved problem we should integrate, while the country checks (receipt validity for VAT recovery, meal caps, mileage rates) plug into the same engine as new rule packs.

**Not doing now, and why:** auto-approving statutory leave (risk too high for the gain); building our own receipt OCR (commodity); client workflows beyond policy overlays (keeps one engine); changing payroll logic (we hand payroll clean, approved records instead).

## 5. How it works

**Flow:** employee or client admin → **Alfie** (Pebl app; later Slack or Teams) → **Policy Engine** → **risk router** → completion or approval → **payroll hand-off** → **audit log**.

This follows Alfie's platform model: Alfie stays the single front door, and the Time team owns the Policy Engine and its packs as a domain capability that Alfie calls as a tool. No second assistant, and no new chat surface to learn.

- **Policy packs, built as modules.** Market baseline → client overlay → contract overlay, each effective-dated and signed off by legal. A client overlay can be more generous than the law, never less; where "more generous" is not obvious (more days but a stricter carry-over), the overlay is tested on every affected employee and ambiguous cases go to legal. Adding a market is configuration plus legal review, not new code.
- **Policy Engine.** Calculates accruals, carry-over, tenure-based entitlement and overtime limits. Same input, same answer, with the rule version attached. When data is missing it returns "undetermined" with the reason, never a default.
- **Risk router, specialist console and audit log.** The router picks the tier from the engine's result, the agent's confidence, the request type and the client's autonomy setting, with an SLA per tier. Specialists see only what the engine cannot decide, pre-filled with the calculation and the gap. The audit log records who or what decided each step under which rule version, and exports what legal needs for regulators.
- **Proactive nudges.** The same engine powers Alfie's insights: leave about to expire, Japan's five-day minimum before the leave year ends, and a warning to a manager when someone is heading toward an overtime cap.

**Engineering choices that decide whether this works**

- **Balances are a ledger, not a number.** Every accrual, use, carry-over and correction is an append-only entry stamped with the rule version that produced it. We can answer "what did we tell this employee on 3 March, and under which rule", and replay balances when a law changes retroactively, as France's 2024 change letting sick leave accrue paid leave did.
- **Calendars are data.** Public holidays differ by region (German states, Alsace-Moselle), China moves weekend days into make-up working days around national holidays, Japan and Korea have substitute holidays, and Hong Kong keeps separate statutory and general holiday lists. Days are evaluated in the employee's own time zone, including daylight-saving days and shifts that cross midnight.
- **A safe contract between Alfie and the engine.** Typed tool calls, an idempotency key on every write, a confirmation step before anything is submitted, and pending requests that hold balance so two requests cannot spend the same days. Alfie acts only for the signed-in person. If the engine is down, Alfie says so and queues the request; it never estimates.
- **Explanations are checked before they are shown.** Every number in Alfie's text must match the engine's output; on a mismatch Alfie falls back to a fixed template.
- **Privacy by design.** Medical documents and diagnoses never go to the language model or to managers, who see only "sick leave" and dates. Data stays in-region where the law requires it (China's PIPL, the EU's GDPR, Korea's PIPA), and retention follows each market's rules.
- **Pack changes show their blast radius.** Before a pack version ships, CI runs legal's golden cases and lists every employee whose balance would change, and by how much. Legal approves that diff, not just the rule text.
- **Payroll cut-off is a first-class date.** Approvals after the cut-off are carried into the next cycle as an explicit correction, and the employee is told when it will be paid.

Full technical design: github.com/chloe4ai/lifecycle-agent (docs/technical-design.md).

## 6. MVP plan

**Scope.** Time off and the overtime check, for employees and client admins, in seven markets: **France, Germany, Japan, China, Taiwan, Hong Kong and South Korea**. Together they cover the rule shapes the engine has to handle: monthly accrual (France), carry-over (Germany), entitlement that counts prior employers (China) or grows with service (Taiwan, Hong Kong, South Korea), and overtime caps set per month (Japan, China, Taiwan) or per week (South Korea). Five of the seven are in Asia, where Pebl is expanding, so the pilot also proves that a new market is configuration plus legal review, not new code.

**Seven packs in four weeks** depends on legal capacity. The packs share one template and are written in parallel with local counsel. A market whose pack is not signed off by the end of week 2 joins the shadow pilot later; the release date does not move.

| Weeks | What happens | Exit gate |
|---|---|---|
| 1–2 | Baseline from ticket data; double-review a sample to measure specialist agreement (A5); write seven market packs and their golden test sets with legal, in parallel from one template; build the balance explanation and overtime check | Legal signs off each pack and golden set; baseline agreed |
| 3–4 | **First release:** 10–15 pilot clients across the seven markets (both service models) in shadow mode; the engine proposes, specialists approve in the console | Live; every proposal logged against the specialist's decision |
| 5–6 | Request types that pass the gate move to auto-complete for self-serve clients; low-volume markets stay in shadow longer rather than lowering the bar | ≥ 600 cases, zero unexplained disagreements, golden set passed, zero exceptions, per type and market |
| 7+ | More markets as policy packs; statutory-leave intake (phase 2) | Each pack passes the same gate |

**What I would test first.** Whether an explained balance is enough to stop tickets (A3). Measure balance-question tickets among pilot employees against a holdout group. If tickets do not fall, the explanation is wrong, and automation alone will not fix it.

## 7. Success metrics

| Type | Metric | Target (assumption until the week-1 baseline) |
|---|---|---|
| **North star** | Requests completed with zero Pebl HR touches | Majority of pilot time-off requests by week 6 |
| Speed | Median time-to-approval | Minutes for auto-complete; within one business day for client approval |
| Efficiency | Specialist touches per 100 employees per month | Down in pilot markets; time moves to tier 3–4 cases |
| **Guardrail** | Compliance exceptions | **Zero.** Any exception returns that request type to shadow mode |
| Guardrail | Wrong-balance rate, reversals and retroactive payroll corrections | Below the manual baseline |
| Quality | "Undetermined" rate, by cause (missing data, rule gap) | Falling each month; data gaps fixed at the source |
| Trust | Balance-question tickets vs holdout; CSAT on lifecycle requests | Tickets down, CSAT up |

## 8. PRD excerpt: "See what I'm owed, then request it"

**Problem.** EOR employees cannot see how their time-off balance is calculated or whether a request follows local rules. They ask HR, wait, and sometimes book time they are not entitled to. Specialists answer the same questions by hand in every country.

**Goal.** In one conversation with Alfie, an employee sees an explained balance and submits a compliant request, with no specialist involved when the case is rule-certain.

**User stories**

- As an employee, I ask "How many days off do I have?" and see my balance with the calculation behind it.
- As an employee, I say "I want the 22nd to the 25th off" and Alfie tells me the days charged, flags public holidays and submits.
- As an employee in a country with tenure-based leave, my entitlement includes verified prior years of work.
- As a client manager, I approve on business grounds only; Alfie has already confirmed the request is compliant.
- As a specialist, I see only the cases the engine cannot decide, each with the calculation and the gap.

**Functional requirements**

- **FR1.** Parse intent, dates, duration (full or half day) and leave type in the employee's language; ask one clarifying question when something is missing.
- **FR2.** Get the balance from the Policy Engine: accrued, used, pending, carry-over and expiry, each with the rule and version.
- **FR3.** Exclude public holidays and non-working days from the days charged, and show which were excluded.
- **FR4.** Before submission, block or warn on conflicts (insufficient balance, a client blackout, missing sick-leave documents past the local threshold) and explain the fix.
- **FR5.** Route by risk tier and the client's autonomy setting; show the employee the approver and expected timeline.
- **FR6.** On approval, update balances, send the approved record to payroll and write every step to the audit log.
- **FR7.** Generate explanations only from engine output, and check every number against it before display. If the engine returns "undetermined", Alfie says so and escalates.
- **FR8.** Tell the employee before leave expires (and, in Japan, before the five-day minimum is missed), with one tap to book.

**Edge cases.** Requests that cross an accrual or carry-over date; part-time schedules and mid-year joiners (pro-rated); leave that spans a rule change (use the effective-dated version); two requests submitted at once (pending requests hold balance); approval after payroll cut-off (corrected next cycle); make-up working days in China; disputed prior tenure (escalate with documents).

**Non-functional.** Explanations in the employee's language, including Traditional Chinese for Taiwan and Hong Kong and Simplified for China; idempotent submission; data visible only to the employee, their approvers and Pebl staff who need it; balance answer in under three seconds; every rule change versioned and reversible.

**Open questions.** Which client overlays are most common? Can prior tenure be verified from documents Pebl already holds? Do client admins want Alfie in Slack or Teams from day one?

## 9. Risks

| Risk | Mitigation |
|---|---|
| The model explains a rule wrongly | Explanations come only from engine output; specialists spot-check a weekly sample |
| The law changes | Effective-dated packs owned by legal; a regulatory change feed; auto-complete pauses for a pack under review |
| Legal cannot sign off seven packs in time | One template, local counsel in parallel; a late market joins later, the release does not slip |
| Clients want different policies | Overlays on the country baseline, which can never go below the legal minimum |
| Specialists do not trust the agent | Shadow mode, a visible agreement score, and specialists help set the gate |
| An error shows up months later | Leading signals instead of waiting: reversals, payroll corrections and the 5% audit after graduation |
| Overtime checks feel like surveillance | Employees see warnings first, in plain words; managers see totals and breaches, not minute-level tracking |

## 10. Prototype

The clickable prototype (chloe4ai.github.io/lifecycle-agent/prototype) walks through five screens: an employee booking leave with Alfie, an overtime warning before a timesheet is submitted, client autonomy settings, the specialist console with its audit trail and regulator export, and the rollout gates for the seven markets.
