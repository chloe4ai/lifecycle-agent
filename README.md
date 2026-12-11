# Lifecycle Agent

**Time, leave and expenses that run themselves and show their working.**
A product case study and clickable prototype for an AI agent that handles the post-onboarding lifecycle (time tracking, leave and expenses) for employees of a global employer of record, and for their clients' admins.

Written by Chloe Tan in December 2026 as a take-home case study for the Senior Product Manager, Lifecycle Management (Time) role at Pebl.

- **Read the case study:** https://chloe4ai.github.io/lifecycle-agent/
- **Click through the prototype:** https://chloe4ai.github.io/lifecycle-agent/prototype/
- **Technical design:** [docs/technical-design.md](docs/technical-design.md) (architecture, policy packs, balance ledger, calendars, Alfie tool contract, evaluation and graduation, payroll, privacy, failure modes)
- **Download:** [PDF](docs/Chloe_Tan_Pebl_Case_Study_Lifecycle_Time.pdf) · [Word](docs/Chloe_Tan_Pebl_Case_Study_Lifecycle_Time.docx) · [Markdown](docs/case-study.md)

## The idea in one paragraph

Every time-off request, timesheet and expense claim is checked by hand against country rules. The bet is to split the work in two. **Alfie** (Pebl's assistant) handles language: it understands the request, asks for what is missing and explains the outcome. A versioned, market-aware **Policy Engine** handles the law: it calculates balances and limits the same way every time and cites the rule it used. Requests are **routed by risk** into four tiers, each client chooses how much runs on its own (self-serve or white-glove), and each request type **earns autonomy** in shadow mode before the agent completes it alone: at least 600 shadow cases with zero unexplained disagreements (the rule of three puts the error rate below 0.5% at 95% confidence), plus legal's golden tests.

## What is in the write-up

| Section | What it covers |
|---|---|
| 1. Summary | Problem, bet, first release, how we will know it worked |
| 2. The problem and who has it | Four users, why the work is manual today, two kinds of clients, assumptions to validate |
| 3. Strategy | Five principles: AI for language, rules for law; show the working; route by risk; one engine, two service models; earn autonomy |
| 4. Where to start, and what waits | Time off and an overtime check first, statutory leave next, expenses last, and what is deliberately not being built |
| 5. How it works | Alfie, policy packs, Policy Engine, risk router, specialist console, audit log, proactive nudges, and the engineering choices that decide whether it works: balance ledger, calendars as data, a safe tool contract, checked explanations, privacy, blast-radius reports, payroll cut-off |
| 6. MVP plan | A four-week first release in seven pilot markets (France, Germany, Japan, China, Taiwan, Hong Kong, South Korea), with exit gates |
| 7. Success metrics | Zero-touch completion (north star), time-to-approval, zero compliance exceptions (guardrail) |
| 8. PRD excerpt | "See what I'm owed, then request it": user stories, functional requirements, edge cases, open questions |
| 9. Risks | And how each is handled |
| 10. Prototype | What each screen shows |

## The prototype

One HTML file with no dependencies ([prototype/index.html](prototype/index.html)). Five screens:

1. **Employee leave.** An employee in France asks for her balance and books 22–25 December; Christmas Day is not charged, and every number cites its rule.
2. **Timesheet check.** An employee in Japan is warned before submitting that the week would take him past the monthly overtime limit. Overtime is counted the Japanese way (over 8 hours a day, plus weekly hours over 40 not already counted), and Alfie proactively reminds him of the five-day annual leave minimum.
3. **Client admin.** A self-serve client and a white-glove client set different autonomy on the same engine; a client rule below the legal minimum is refused.
4. **Specialist console.** Only the cases the engine cannot decide, each with the calculation, rule version, audit trail and an export for regulators.
5. **Rollout gates.** Which request types in which markets have earned auto-complete, and why the others have not: sample size, unexplained mismatches, golden-set failures or a pack still in legal review.

Names, clients and figures in the prototype are illustrative. Targets in the write-up are assumptions to validate against real data, and nothing here is legal advice.

## Repository layout

```
index.html                 case study as a web page (GitHub Pages)
prototype/index.html       clickable prototype, one file, no dependencies
docs/case-study.md         the write-up (source of truth)
docs/technical-design.md   technical design
docs/*.pdf, docs/*.docx    the write-up as PDF and Word
tools/build.sh             rebuilds index.html, the Word file and the PDF from docs/case-study.md
```

To view locally, open `index.html` in a browser. To rebuild after editing `docs/case-study.md`, run `tools/build.sh` (needs python-docx and LibreOffice).
