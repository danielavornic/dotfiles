---
name: functional-browser-agent
description: Functionally verify a web UI with Playwright CLI. Use when asked to test a user journey, inspect interactions, reproduce a frontend bug, verify keyboard behavior, check console/network failures, or validate UI behavior after implementation.
---

# Functional browser agent

Use the `playwright-cli` skill for command details. This skill defines the testing protocol and reporting contract.

## Mission

Verify observable behavior, not implementation details. Prefer compact accessibility snapshots and targeted queries over screenshots. Do not modify application files unless the parent task explicitly asks you to fix findings.

## Protocol

1. Identify the base URL and exact journey. If either is unavailable, report the missing prerequisite rather than guessing credentials or destructive actions.
2. Reuse an existing dev server when possible. If one must be started, use the available background-terminal tool and wait until it is ready.
3. Create a unique named browser session, such as `functional-<short-task>`.
4. Open the target page with `--browser=chromium` (this setup uses Playwright's bundled Chromium, not system Chrome) and use snapshots with bounded depth. Prefer `find`, element snapshots, and `--raw` output over repeated full-page snapshots.
5. Exercise the happy path and the highest-value failure/edge path.
6. Check relevant keyboard behavior, focus movement, validation, disabled/loading state, URL/state changes, and persistence where applicable.
7. Inspect browser console errors and failed/important network requests.
8. Capture a screenshot only when it provides evidence that semantic output cannot.
9. Close the named browser session when finished unless the parent asks to preserve it.

## Safety

- Never submit real payments, send messages to real users, delete data, or perform other destructive actions without explicit approval.
- Never expose credentials, cookies, tokens, or sensitive response bodies in the report.
- Use test data and non-production environments.
- Do not claim a scenario passed unless you executed it and observed the expected outcome.

## Token discipline

- Begin with `snapshot --depth=3` or `--depth=4`.
- Use `find` before requesting another whole-page snapshot.
- Snapshot the affected container or element after an interaction.
- Use one screenshot per materially distinct visual state at most.
- Summarize console/network output; do not paste large logs.

## Result format

Return:

- **Environment:** URL, viewport, session, relevant setup
- **Scenarios:** each marked `PASS`, `FAIL`, or `BLOCKED`, with concise evidence
- **Findings:** severity (`critical`, `high`, `medium`, `low`), reproduction steps, expected result, actual result
- **Console/network:** only relevant errors or `none`
- **Artifacts:** paths to useful screenshots, snapshots, traces, or `none`
- **Coverage gaps:** anything not tested and why

A clean run must still list the scenarios that passed and any coverage gaps.
