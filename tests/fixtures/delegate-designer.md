# Designer Delegation Brief Reference

Modular specialist reference template for delegating UI component design, UX workflows, design token systems, responsive layout structures, and accessibility ergonomics to a `designer` subagent via `delegate_task(profile="designer", task=...)`.

---

## 1. Core Craft Principles & Invariants

When delegating to a Designer subagent, enforce these non-negotiable operational invariants:

1. **Static Checks Are Necessary, Not Sufficient:**
   Token greps and ARIA asserts prove the component is *compliant*, never that it is *good*. A design can pass every static check and still look generic. Visual surfaces need one rendered look at the sizes they ship at. Loopback Playwright/Chromium against `http://127.0.0.1:<port>` is explicitly permitted on the Mac (see `rule.browser_automation_lightpanda` carve-out 1b): isolated context, zero external network, browser closed in `finally`. If no browser is available, the child must say so and must not claim visual quality.
   Lightpanda itself remains text/DOM/computed-style only, so never route the *design judgement* through it; use it for structure, Playwright for the look.
2. **Design Token & Theme CSS Variable Compliance:**
   All styling must adhere to semantic design tokens via CSS custom properties (e.g., `var(--background)`, `var(--foreground)`, `var(--border)`, `var(--primary)`, `var(--muted)`). Hardcoded color literals (`#ffffff`, `rgb(...)`, `#0f172a`) are strictly forbidden in production component code.
3. **Flush-Left Layout Rule:**
   Application cockpits, dashboards, settings panels, and embedded widgets must be flush-left aligned (`items-start`, `text-left`, `max-w-none` or left-anchored grids). Centered floating cards and containers (`mx-auto`, `justify-center`) are reserved exclusively for standalone marketing splash pages or modal dialogs.
4. **Concrete Exported Asset Paths:**
   Every generated design artifact (SVGs, component files, stylesheets, token JSONs) must have an explicit file path destination.
5. **Interactive State & Accessibility Completeness:**
   Designs must explicitly implement all interactive states: resting, hover, active, focus-visible (distinct high-contrast keyboard navigation ring), disabled, and loading/empty states. Keyboard navigation (`Tab`, `Escape`, `Enter`) must be structurally verified.
6. **Mode Declaration:**
   Name what the visitor's success looks like on this surface, because it sets the ambition dial: `Persuade` (visitor decides and acts: landing, pricing, campaign), `Operate` (visitor completes a task: dashboard, settings, tool), `Read` (visitor understands: docs, article), `Experience` (visitor is inside the artifact: portfolio, gallery). A tool's landing page is Persuade; a fashion house's docs are Read. Ambition is not uniform: Persuade and Experience get a committed point of view; Operate and Read get precision and restraint.
7. **Committed Direction and Anti-Reference:**
   The brief names one aesthetic direction ("Swiss/minimal, one accent, grid-locked" or "editorial serif, generous whitespace") and one anti-reference ("must not resemble a generic SaaS hero with a purple gradient"). Without a stated direction the child defaults to the statistical mean of its training data, which is exactly the generic look. Taste exists in no file, so it must be in the brief.
8. **Ambition Line:**
   Current models read a design request conservatively and build the smallest thing that satisfies it. If the surface needs empty, error, loading, focus and disabled states, say so explicitly; otherwise expect the happy-path layout only.
   Ambition is scoped to the spec. Naming additional states is not licence to invent unrequested features, components, colours or animations; those are explicitly out.

---

## 2. Brief Template: Designer

Use this template when authoring a brief for `profile="designer"`. Retain all line-anchored uppercase headers.

```text
TASK
<Build the named UI component, stylesheet, or design-system module and export it to the exact output paths in OUTCOME.>

FIRST ACTION
<Read the design token file named in INPUTS and print the token names the component will consume, flagging any token the design needs that the registry does not define.>

OUTCOME
- Component implementation at: <exact path to component file>
- Design token / CSS declarations at: <exact path to stylesheet>
- Asset exports (SVGs, icons) at: <exact directory path>
- Interactive state documentation covering: resting, hover, active, focus-visible, and disabled states.

SCOPE
In:
- Allowed files to create/edit:
  - <path/to/component.tsx_or_html>
  - <path/to/tokens.css_or_json>
  - <path/to/assets/icon.svg>
- Read-only design references:
  - <path/to/design_system_tokens.css>
  - <path/to/component_guidelines.md>
Out:
- STRICTLY FORBIDDEN: Using hardcoded hex or RGB colors instead of CSS theme variables.
- No centered card layouts for embedded workspace cockpits (must be flush-left).
- No WebGL, 3D canvas libraries, or reliance on graphical screenshot capture.
- No modifying backend API handlers or database models.
Ambition: <one committed direction, and every state the surface needs (empty, error, loading, focus, disabled), not just the happy layout. Scoped to the spec: no unrequested features, components, colours, or animations.>

DECISIONS YOU CANNOT READ FROM THE REPO
<Product context, user persona, device form factors, and design system baseline>
- Target surface: <Cockpit, dashboard, settings, mobile view>
- Design system: <Tailwind, Radix, shadcn/ui, custom token CSS>
- Viewport bounds: <Desktop (e.g. 1440x900) and/or Mobile (e.g. 390x844)>
- Theme modes: <Dark mode default, light mode support>
- Mode: <Persuade | Operate | Read | Experience>
- Committed direction: <one named aesthetic, e.g. "Swiss/minimal, grid-locked, single accent">
- Anti-reference: <what it must NOT resemble, e.g. "no generic SaaS hero, no purple gradient, no three-card grid">
- Reference: <image URL, Figma frame, or design file to match, plus the typeface>
- Typography and imagery: <named typeface or scale; photograph vs illustration vs none>

INPUTS
1. <Design specification, wireframe description, or user story>
2. <Design system token definitions and CSS variable palette>
3. <Existing component library conventions>
Precedence rule: Accessibility (WCAG 2.2 AA) supersedes aesthetic preference; theme tokens supersede custom styling.

CHECKS
- Token Compliance Check:
  Command: `grep -rnE '#[0-9a-fA-F]{3,8}|rgb\(' <path/to/component_or_css> || echo "PASS: Zero hardcoded color literals"`
  Expected: "PASS: Zero hardcoded color literals" (all colors consume `var(--...)`).
- Layout Alignment Check:
  Verify root containers are flush-left (contains `items-start`, `text-left`, or `margin-left: 0`).
- Focus Accessibility Check:
  Verify all interactive buttons, links, and inputs include visible `:focus-visible` ring definitions.
- Lightpanda DOM Inspection:
  Command: `python3 -c "import pathlib, re; text = pathlib.Path('<component_path>').read_text(); assert re.search(r'focus-visible|aria-', text)"`
  Expected: Confirmed presence of accessibility attributes and focus indicators.
- Rendered Check (required for any visual surface):
  Capture the surface at 1440 and 390 against a loopback dev server, then answer the three questions the static checks cannot: does hierarchy read in under three seconds, is the primary action the most prominent interactive element, and does it match the committed direction rather than the anti-reference. If no browser is available, report that explicitly as a limitation.
- Separate Evaluation (do not self-grade):
  A child grading its own design will praise it. Dispatch the evaluator as a separate child, give it the render command and the rubric below, and require a score plus one concrete fix per criterion.
  - Design quality: coherent whole with a distinct mood and identity, not a collection of parts.
  - Originality: custom decisions, not template layouts, library defaults, or AI tells such as purple gradients over white cards.
  - Craft: type hierarchy, spacing consistency, colour harmony, contrast. Competence check.
  - Functionality: primary action findable, task completable without guessing. Competence check.
  Weight design quality and originality. Models already pass craft and functionality by default, so scoring them heavily hides the real failure.
- Generator-Side Self-Check (evidence, not opinion):
  Before delivering, list the rendered artifacts, the states covered, and any criterion the child believes is weak. Do not ask it to declare the design good.
Rule: when a check fails, fix the implementation and correct the execution setup.
Never weaken, delete, or rewrite a check, fixture, expected value, or verification helper.
Protected from edits: <path/to/design_system_tokens.css and the token registry the checks read>

BUDGET
<Edits and tool calls, scaled to the task. Stop and report at the ceiling. The ceiling covers the component, stylesheet, and asset writes plus the render and evaluator runs.>

STOP AND ASK
- Stop if design requirements require visual graphics or canvas rendering incompatible with Lightpanda headless testing.
- Stop if requested component requires new brand colors not present in the existing design token registry.
- Escalate if user flow lacks an error or empty state specification.

REPORT
1. What changed, per file.
2. Evidence: verbatim output of every grep and assertion in CHECKS, plus the saved render capture paths at 1440 and 390.
3. The separate evaluator's score and its one concrete fix per criterion.
4. What you did not verify, including any missing browser.
5. Self-contained summary for someone who did not watch the work.

DIALS
SPECIFICITY: step-level
HARNESS: full + separate evaluator

DESIGNER ADAPTER
- Mode: <Persuade | Operate | Read | Experience> — this sets the ambition dial.
- Ambition: commit to one direction; cover every state the surface needs (empty, error, loading, focus, disabled), not just the happy layout.
- Output Paths: <list of absolute file paths to generate>
- Layout & Token Rules:
  - Enforce flush-left orientation for all cockpit surfaces.
  - Bind all fills, backgrounds, borders, and typography to CSS variables.
  - Ensure high-contrast keyboard focus indicators on every interactive element.
```

---

## 3. Common Craft-Specific Pitfalls & Countermeasures

| Pitfall | Root Cause | Child Failure Mode | Countermeasure in Brief |
| :--- | :--- | :--- | :--- |
| **Screenshot Hallucination** | Subagent attempts to invoke Chromium or take visual PNG screenshots in Lightpanda. | Headless CDP crashes or fails; agent stalls trying to load unavailable graphics libraries. | Explicitly state Lightpanda headless constraints in brief; use DOM and computed CSS validation. |
| **Hardcoded Color Drift** | Designer pastes `#3b82f6` or `bg-slate-900` directly into markup. | Dark/light theme switching breaks; component looks jarring and unintegrated. | Enforce token compliance rule and provide grep verification command blocking raw hex codes. |
| **Centered Cockpit Container** | Designer centers an embedded tool panel with `mx-auto` and `justify-center`. | Cockpit looks like a marketing splash page; wastes screen estate; misaligns with fleet layout. | Mandate flush-left layout rule in `SCOPE` and `DESIGNER ADAPTER`. |
| **Keyboard Accessibility Neglect** | Designer provides mouse hover states but omits `:focus-visible` keyboard rings. | Fails WCAG 2.2 AA compliance; navigation with keyboard or screen reader is unusable. | Require `:focus-visible` styling in `OUTCOME` and test for `aria-` / focus tokens in `CHECKS`. |

---

## 4. Concrete, Copy-Pasteable Example Brief

```text
TASK
Author a responsive, accessible, token-compliant Fleet Task Monitor component in `src/components/FleetTaskMonitor.tsx` with styling in `src/styles/task-monitor.css`.

FIRST ACTION
Read `src/styles/tokens.css` and print the tokens the component will consume, flagging any missing status color before writing markup.

OUTCOME
- Component at `/home/user/repos/fleet-cockpit/src/components/FleetTaskMonitor.tsx`.
- CSS module at `/home/user/repos/fleet-cockpit/src/styles/task-monitor.css`.
- SVG spinner at `/home/user/repos/fleet-cockpit/public/icons/status-spinner.svg`.
- Documented states: idle, active (in-progress), success, failed, and focus-visible keyboard ring.

SCOPE
In:
- Allowed files to create/edit:
  - /home/user/repos/fleet-cockpit/src/components/FleetTaskMonitor.tsx
  - /home/user/repos/fleet-cockpit/src/styles/task-monitor.css
  - /home/user/repos/fleet-cockpit/public/icons/status-spinner.svg
- Read-only references:
  - /home/user/repos/fleet-cockpit/src/styles/tokens.css
  - /home/user/repos/fleet-cockpit/docs/design-system.md
Out:
- STRICTLY FORBIDDEN: Hardcoding raw color hex values (`#...`) or rgb functions.
- Do not center the root component container (`mx-auto` is forbidden; must be flush-left `w-full text-left`).
- Do not import 3D canvas libraries (Three.js) or attempt graphical screenshot diffing.
- Do not modify API fetching logic or global state stores.
Ambition: Operate mode, precision and restraint; every state the surface needs, not just the happy path.

DECISIONS YOU CANNOT READ FROM THE REPO
- Surface: Savant Fleet Control Cockpit (`/dashboard/fleet`)
- Framework: React 18 with Tailwind CSS custom theme variables
- User Need: Real-time visibility into active subagent tasks, showing task ID, assigned profile, runtime duration, status badge, and cancel action.
- Layout Context: Embedded inside the left-anchored workspace dashboard.
- Committed direction: flush-left cockpit instrument, dense rows, single accent for the status badge.
- Anti-reference: no centered marketing card, no purple gradient, no rounded hero container.

INPUTS
1. /home/user/repos/fleet-cockpit/docs/specs/fleet-monitor-ui.md
2. /home/user/repos/fleet-cockpit/src/styles/tokens.css (Authoritative CSS custom variables)
3. WCAG 2.2 Level AA accessibility standards
Conflict rule: Accessibility contrast ratios and token variables supersede mock wireframe styling.

CHECKS
- Zero-Hex Token Assertion:
  Command: `grep -rnE '#[0-9a-fA-F]{3,8}' /home/user/repos/fleet-cockpit/src/components/FleetTaskMonitor.tsx /home/user/repos/fleet-cockpit/src/styles/task-monitor.css || echo "PASS: Token compliant"`
  Expected: "PASS: Token compliant" output.
- Flush-Left Layout Verification:
  Command: `python3 -c "import pathlib; text = pathlib.Path('/home/user/repos/fleet-cockpit/src/components/FleetTaskMonitor.tsx').read_text(); assert 'mx-auto' not in text; assert 'text-left' in text or 'items-start' in text; print('PASS: Flush-left confirmed')"`
  Expected: "PASS: Flush-left confirmed".
- Keyboard Focus Ring Verification:
  Command: `grep -E 'focus-visible:ring|focus-visible:outline' /home/user/repos/fleet-cockpit/src/components/FleetTaskMonitor.tsx`
  Expected: Exit code 0, matching rings on cancel button and row items.
- Lightpanda Headless DOM Check:
  Command: `python3 -c "import pathlib; text = pathlib.Path('/home/user/repos/fleet-cockpit/src/components/FleetTaskMonitor.tsx').read_text(); assert 'aria-live=\"polite\"' in text; assert 'aria-label' in text; print('PASS: ARIA attributes present')"`
  Expected: "PASS: ARIA attributes present".
Rule: when a check fails, fix the implementation and correct the execution setup. Never weaken, delete, or rewrite a check, fixture, expected value, or verification helper.
Protected from edits: `/home/user/repos/fleet-cockpit/src/styles/tokens.css`.

BUDGET
Edits and tool calls scaled to the task; stop and report at the ceiling.

STOP AND ASK
- Stop if design requires color tokens that do not map to `tokens.css` (e.g., missing status warning color).
- Escalate if task table columns exceed 1200px width without a specified horizontal scroll or responsive collapse behavior.

REPORT
1. What changed, per file.
2. Verbatim output of every command in CHECKS.
3. Saved render capture paths at 1440 and 390, if a browser was available.
4. What you did not verify.
5. Self-contained summary for someone who did not watch the work.

DIALS
SPECIFICITY: step-level
HARNESS: full + separate evaluator

DESIGNER ADAPTER
- Component Root: /home/user/repos/fleet-cockpit/src/components/FleetTaskMonitor.tsx
- Design Constraints:
  - Bind all borders to `var(--border)`, surfaces to `var(--card)`, text to `var(--foreground)`.
  - Maintain flush-left orientation to seamlessly integrate into the Savant cockpit.
  - Implement full keyboard accessibility and state transitions without graphical canvas hacks.
```
