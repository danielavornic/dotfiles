Run a token-efficient UI verification workflow for: {{task}}

Target URL: {{url}}

Use the `workflow` tool. Do not modify application files unless `{{task}}` explicitly asks for fixes.

Create these phases:

1. **Functional review**
   - Run one agent using the `functional-browser-agent` and `playwright-cli` skills.
   - Give it the target URL and requested journey.
   - Use a fast/low-cost model at `low` or `medium` effort when one is available; otherwise inherit the parent model.
   - Require a structured result containing environment, scenarios, findings, console/network errors, artifacts, and coverage gaps.

2. **Visual review**
   - Run only after the functional agent confirms the relevant state is reachable.
   - Run one agent using the `visual-ui-reviewer`, `impeccable`, and `playwright-cli` skills.
   - Give it only the relevant functional findings and target state, not the complete functional transcript.
   - Use a model with visual capability if screenshots are needed, at `medium` effort; otherwise inherit the parent model.
   - Require a structured result containing reviewed viewports/states, defects, important issues, polish opportunities, strengths, artifacts, and coverage gaps.

3. **Synthesis**
   - Synthesize in the workflow script when findings are already clear; spawn another agent only if findings conflict or require substantial diagnosis.
   - Deduplicate findings and rank them by user impact.
   - Clearly distinguish observed defects from untested assumptions.

Token constraints:

- Accessibility snapshots before screenshots.
- Snapshot depth 3–4 initially; use targeted element snapshots afterward.
- At most one screenshot per materially distinct state and viewport.
- Never paste large snapshots, traces, console logs, or network bodies into another agent prompt.
- Return artifact paths and concise evidence instead.

Safety:

- Do not perform destructive actions, contact real users, expose credentials, or use production unless explicitly approved.
- Mark unavailable credentials/data as `BLOCKED`.

Return a concise verification report with prioritized findings, passes, evidence, artifacts, and coverage gaps.
