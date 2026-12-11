# Lifecycle Agent: technical design

Companion to the [case study](case-study.md). This is a proposal written from the outside: names, numbers and interfaces are assumptions to check against Pebl's real systems in week 1.

## 1. What has to be true

- **Deterministic law.** The same employee, dates and rule version always give the same balance, limit and decision.
- **Explainable.** Every number can be traced to the rule, its version and the input data that produced it, today and years later.
- **Safe to automate.** The language model never produces a number, a limit or an eligibility decision. If the engine cannot decide, a person does.
- **Cheap to extend.** A new market is a new policy pack and its tests, reviewed by legal, not new engine code.

Not in scope: payroll calculation (we hand payroll approved records), benefits, and onboarding or offboarding flows (they consume balances through the same API).

## 2. Architecture

```mermaid
flowchart LR
  E[Employee / client admin] --> A[Alfie<br/>language, intent, explanation]
  A -- typed tool calls --> API[Lifecycle API]
  API --> PE[Policy Engine<br/>pure functions]
  PE --> PK[(Policy packs<br/>versioned, effective-dated)]
  PE --> CAL[(Calendars<br/>holidays, make-up days)]
  API --> L[(Balance ledger<br/>append-only)]
  API --> RR[Risk router]
  RR --> T1[Auto-complete]
  RR --> T2[Client approval]
  RR --> T3[Specialist console]
  RR --> T4[Legal review]
  T1 & T2 & T3 & T4 --> OB[Outbox] --> PR[Payroll]
  API --> AU[(Audit log<br/>write-once)]
```

Alfie is the only front door, following its platform model: the Time team owns the Lifecycle API, the Policy Engine and the packs, and Alfie calls them as tools.

## 3. Policy packs

A pack is data plus tests, layered **market baseline → client overlay → contract overlay**.

```yaml
id: FR-PTO-001
version: 2026.06
effective: { from: 2026-06-01 }
market: FR
owner: legal-fr
source: "Code du travail L3141-3"
accrual:
  unit: working_days_ouvrables     # 2.5 per month, 30 per year
  per_month: 2.5
  reference_period: { start: "06-01", end: "05-31" }
  accrues_during: [work, paid_leave, sick_leave_non_occupational]   # 2024 change, capped by its own rule
rounding: up_to_whole_day          # rounding is a pack rule, never a code default
display_as: working_days_ouvres    # 2.08 per month shown to employees
tests: golden/FR-PTO-001/*.yaml    # written with legal; every case has an expected result
```

Rules:

- **Effective-dated.** A request that spans a change is evaluated day by day with the version in force on each day.
- **Overlays can only be more generous.** The engine checks this per employee, not per rule: "two more days but a stricter carry-over" is evaluated on every affected employee's real data, and anything that is better for some and worse for others goes to legal.
- **Signed releases.** A pack version ships only after CI passes its golden cases and legal approves the **blast-radius report**: every employee whose balance would change, by how much, and why.
- **Undetermined is a valid answer.** Missing data (no start date, unverified prior tenure, no schedule) returns `undetermined` with a reason code. There are no defaults that quietly guess.

## 4. Calendars and time

Bugs in this area are frequent, small and expensive, so calendars are data with owners.

| Concern | Handling |
|---|---|
| Regional public holidays | Calendar per region (German states, Alsace-Moselle in France), resolved from the employee's work location |
| Make-up working days | China moves weekend days into working days around national holidays; the calendar marks them as working days |
| Substitute holidays | Japan and Korea move a holiday that falls on a weekend; Hong Kong keeps separate statutory and general holiday lists |
| Time zones | Every date is evaluated in the employee's IANA zone (`Asia/Tokyo`), never the server's or the manager's |
| Daylight saving | 23- and 25-hour days are counted as worked, not as calendar arithmetic |
| Night shifts | A shift is attributed to days and weeks by the market's rule, not by the date it started |
| Part-time and joiners | Accrual is pro-rated from the contract schedule and start date in the ledger |

## 5. Balances as a ledger

Balances are never stored as a mutable number. They are the sum of append-only entries:

```
entry_id, employee_id, kind (accrual | use | hold | release | carry_over | expiry | correction),
amount, unit, effective_date, recorded_at, rule_id, rule_version, request_id, actor, reason
```

- **As-of queries.** `effective_date` (when it applies) and `recorded_at` (when we knew) are kept apart, so we can answer both "what is the balance on 1 March" and "what did we tell her on 3 March".
- **Retroactive changes.** When a law changes backwards (France's 2024 change letting non-occupational sick leave accrue paid leave), we replay the affected periods with the new version and post `correction` entries. Nothing is rewritten.
- **Holds.** A submitted request posts a `hold`, so two requests cannot spend the same days. Approval turns it into `use`; rejection posts `release`.
- **Termination.** The final balance feeds the leave payout in markets that pay out unused leave, which is why ledger accuracy matters beyond time off.

## 6. Alfie tool contract

```
get_balance(employee_id, as_of)                  -> balance + entries + rule refs
quote_request(employee_id, type, dates, part)    -> days charged, conflicts, tier, explanation facts
submit_request(quote_id, idempotency_key)        -> request_id, approver, expected time
check_timesheet(employee_id, week, hours[])      -> overtime by rule, limits, warnings
```

- **Quote, then confirm.** Alfie shows the quote and the employee confirms before `submit_request`. A quote expires if the inputs or the pack version change.
- **Idempotency.** Every write carries a key; a retried call returns the first result.
- **Least privilege.** Alfie's token is scoped to the signed-in person. An employee cannot read a colleague's data by asking; a manager cannot approve their own request.
- **Numbers come from facts.** The API returns structured facts. Alfie writes the sentence, and a checker compares every number in the text with the facts before it is shown. On a mismatch Alfie uses a fixed template.
- **Engine unavailable.** Alfie says it cannot check right now and offers to queue the request. It never estimates a balance.

## 7. Risk routing

| Tier | When | Who decides | SLA (assumption) |
|---|---|---|---|
| 1 Auto-complete | Rule-certain, low impact, type has graduated in this market, client allows it | Engine | Minutes |
| 2 Client approval | Rule-certain, needs a business yes | Client manager | 1 business day |
| 3 Specialist | Undetermined, low confidence, over a limit, overlay ambiguity | Pebl specialist | 1 business day |
| 4 Legal | Statutory leave, disputes, anything touching termination | Specialist with legal | Case by case |

The client's autonomy setting can only move a request to a *higher* tier, never lower than the engine's result. Unanswered approvals escalate to a delegate after the SLA.

## 8. Evaluation and graduation

Agreement on a small sample proves less than it seems.

| Shadow cases with zero errors | 95% upper bound on error rate (rule of three) |
|---|---|
| 300 | 1.0% |
| 600 | 0.5% |
| 1,000 | 0.3% |
| 3,000 | 0.1% |

- **Gate per request type and market:** at least 600 shadow cases, zero unexplained disagreements, 100% on legal's golden set, zero compliance exceptions.
- **Specialist baseline first.** Week 1 double-reviews a sample to measure how often specialists disagree with each other. Disagreements between specialists mean the rule is unclear: that goes to legal, not into the agent's score.
- **Adjudicate, don't just count.** Each engine–specialist disagreement is tagged: engine wrong, specialist wrong, rule unclear, or data missing. Only "engine wrong" counts against the engine, and every one becomes a golden case.
- **Blind sample.** For part of the shadow traffic, specialists decide without seeing the engine's proposal, so agreement is not inflated by anchoring.
- **Stratify.** Rare cases (cross-period requests, part-time, rule changes) are tested from the golden set, because volume alone will never cover them.
- **Low-volume markets** stay in shadow longer or remain assisted. The bar does not drop.
- **After graduation,** 5% of completions are still audited, and reversals, payroll corrections and specialist overrides are watched as leading signals. One compliance exception sends the type back to shadow.

## 9. Payroll integration

- Approved records leave through an **outbox** (written in the same transaction as the ledger entry) so a payroll outage never loses an approval.
- **Cut-off is a first-class date.** An approval after cut-off becomes an explicit correction in the next cycle, and the employee is told when it will be paid.
- **Daily reconciliation** compares what payroll paid with the ledger; any difference opens a specialist case.

## 10. Privacy and security

- **Data minimisation.** Medical documents and diagnoses are stored apart and never sent to the language model; the engine needs only the leave type, dates and a "document received" flag. Managers see "sick leave" and dates.
- **Residency.** Personal data stays in-region where the law requires it (China's PIPL, the EU's GDPR, Korea's PIPA), and cross-border transfers follow each market's mechanism.
- **Prompt injection.** Uploaded documents are treated as data. Text inside them cannot change tool calls or permissions.
- **Retention** follows each market's rules for time and leave records; deletion requests are reconciled with legal retention duties.
- **Germany** requires employers to record working time (Federal Labour Court, 2022), so the timesheet data is a compliance record in its own right.

## 11. Observability

- Per market and request type: tier mix, undetermined rate by reason, time-to-approval, specialist overrides, reversals, payroll corrections.
- Alerts: a new disagreement in a graduated type, a pack with rising undetermined rate, an approval queue past its SLA, an outbox backlog.

## 12. Failure modes

| Failure | Behaviour |
|---|---|
| Engine or pack store down | Alfie queues the request and says so; nothing is estimated |
| Language model down | Fixed-template answers from engine facts; requests still work through forms |
| Payroll down | Outbox retries; reconciliation catches any gap |
| Bad pack version shipped | Roll back to the previous version; replay affected ledger periods; affected employees are told |
| Duplicate submission | Idempotency key returns the first result |
| Approver absent | Escalate to delegate after the SLA |

## 13. Open questions for week 1

- Where do start dates, schedules and prior tenure live today, and how complete are they?
- What share of leave requests still goes to a person, and why?
- How often do specialists disagree with each other on the same case?
- Which client overlays are most common, and can any be compared with the law automatically?
- What are the payroll cut-offs per market, and how are late changes handled now?
