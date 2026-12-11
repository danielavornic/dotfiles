---
name: feature-browser-verification
description: "Implement or repair a frontend feature through a browser-verified feedback loop: prepare the app, implement, functionally test with Playwright CLI, diagnose confirmed failures, fix and retest, then perform a final visual review. Use when the user asks to build or fix a UI feature and verify it in the browser, or asks for an implement-test-fix-review loop."
---

# Feature browser verification

Use this skill as the builder loop. Use `/ui-verify` separately when the user wants an independent, read-only QA gate.

Load and apply these supporting skills when their phase begins:

- `vercel-react-best-practices` while inspecting and changing React code
- `playwright-cli` for browser operation
- `functional-browser-agent` for behavioral verification
- `visual-ui-reviewer` and `impeccable` for final visual review

Follow all repository instructions. Do not weaken tests, bypass types, or modify generated files to make a scenario pass.

## Required task inputs

Derive these from the request and repository where possible:

- feature and acceptance criteria
- target app and URL
- user journey and expected observable result
- authentication/test-data prerequisites
- permitted data mutations
- whether confirmed defects may be fixed
- relevant desktop/mobile viewports

If a missing input makes testing unsafe or impossible, ask one focused question. Never guess credentials, production access, or permission for destructive actions.

## Loop

### 1. Inspect

- Read app-specific instructions and nearby feature patterns.
- Translate the request into a short list of observable acceptance scenarios.
- Identify the narrowest relevant checks and browser route.
- Avoid broad abstractions or unrelated cleanup.

### 2. Prepare

- Reuse an existing app server if available.
- Otherwise start the narrowest relevant dev command with the background-terminal tool.
- Wait for readiness and retain the terminal id.
- Use a uniquely named Playwright Chromium session.
- Establish a safe authenticated/test-data state or mark blocked scenarios explicitly.

### 3. Implement

- Make the smallest coherent change satisfying the acceptance criteria.
- Preserve API, routing, i18n, accessibility, and generated-file boundaries.
- Run cheap targeted static/unit checks before browser testing when practical.

### 4. Functional verification

Apply `functional-browser-agent` and verify observable behavior. At minimum, when relevant, inspect:

- happy path and highest-value failure path
- keyboard/focus behavior
- required validation and error recovery
- disabled, pending, loading, empty, and success states
- URL and visible state changes
- relevant request outcome
- persistence after reload
- console errors and important failed requests

A click alone is not evidence of success. Confirm the expected resulting UI and persistence where applicable.

### 5. Diagnose and fix

- Treat browser findings as evidence, not automatically as root causes.
- Reproduce each proposed defect before changing code.
- Fix only confirmed defects within scope.
- Add or update automated tests for meaningful behavior changes when practical.
- Do not let the reviewing agent directly rewrite code unless the orchestration explicitly assigns it an implementation phase.

### 6. Targeted retest

- Rerun every failed scenario affected by a fix.
- Run a compact happy-path regression.
- Do not repeat unrelated screenshots or full snapshots.
- Stop after two unsuccessful fix/retest cycles and report the remaining blocker rather than looping indefinitely.

### 7. Visual review

Only after the relevant functional journey passes:

- Apply `visual-ui-reviewer` and `impeccable`.
- Review the important final state at one relevant desktop and one mobile viewport.
- Check hierarchy, density, spacing, alignment, typography, contrast, focus visibility, targets, overflow, truncation, layout stability, and responsive adaptation.
- Fix clear in-scope defects when permitted, then perform one targeted visual recheck.
- Keep optional redesign ideas separate from defects.

### 8. Cleanup and report

- Close browser sessions.
- Stop only background terminals started by this task, unless the user asks to leave them running.
- Remove temporary browser artifacts unless they are useful evidence; never commit auth state or sensitive artifacts.
- Report changed files, targeted checks, browser scenarios, evidence, artifacts retained, coverage gaps, and checks not run.

## Workflow delegation

Use the `workflow` tool only when the user explicitly requests a workflow/ultracode or when the task clearly requires phased multi-agent orchestration and policy permits it.

Recommended assignments:

- **Implementer:** strong coding model, medium/high effort
- **Functional reviewer:** fast lower-cost model, low/medium effort, structured result
- **Visual reviewer:** visually capable model when screenshots are needed, medium effort, structured result
- **Synthesis:** parent script/model unless findings conflict; avoid a fourth agent by default

Keep implementation and review contexts separate. Pass reviewers acceptance criteria, URL, safe test constraints, and relevant changed-file summary—not the full implementation transcript. Pass downstream agents concise structured findings and artifact paths, never large snapshots or logs.

## Token discipline

- Start snapshots at depth 3–4.
- Prefer `find`, targeted element snapshots, and concise raw evaluations.
- Use screenshots only for visual evidence, at most one per materially distinct state and viewport.
- Reuse browser and authenticated sessions during one task.
- Retest only affected scenarios after fixes.
- Summarize console/network output rather than forwarding full logs.

## Safety

- Never use production or real customer data unless explicitly authorized.
- Never submit payments, contact real users, delete records, or perform irreversible actions without explicit approval.
- Do not expose credentials, cookies, tokens, or sensitive response bodies.
- Use designated test entities and restore mutable test data when requested.

## Final report format

- **Implemented:** concise changed behavior and files
- **Functional scenarios:** `PASS`, `FAIL`, or `BLOCKED`, with evidence
- **Fixes from browser findings:** confirmed defect → root cause → fix → retest result
- **Visual review:** blocking defects, important issues, optional polish, strengths
- **Checks:** commands and outcomes
- **Artifacts:** retained paths or `none`
- **Coverage gaps:** untested states and why
