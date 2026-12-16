---
name: planning-and-breakdown
description: Breaks ML research workflows, experimental designs, and engineering specs into small, verifiable tasks with explicit acceptance criteria and checkpoints. Use when planning a new experiment, structuring a research pipeline, estimating scope, or parallelizing ablations across sessions.
---

# Planning and Task Breakdown

## Overview

Decompose research hypotheses, experimental pipelines, and codebase changes into small, falsifiable tasks with explicit acceptance criteria. Every task should be small enough to implement, run, and verify in a single focused session without introducing data leakage, config drift, or unverified assumptions.

## When to Use

- You have a research proposal, experiment spec, or architecture idea and need to break it into implementable steps
- An experiment or codebase refactor feels too large to start directly
- Work needs to be parallelized across multiple agents, seeds, or ablations
- You need to map dependencies between data splits, preprocessing, models, configs, and evaluation
- The implementation order isn't obvious

**When NOT to use:** Single-file changes with obvious scope, or when the task list is already explicitly defined.

## The Planning Process

### Step 1: Enter Plan Mode

Before writing any code or modifying configs, operate in read-only mode:

- Read the spec, existing configs (`configs/`), and relevant modules (`src/`, `tests/`)
- Identify existing patterns, Hydra conventions, and environment setup (`pyproject.toml`)
- Map dependencies across data, modeling, training, and evaluation components
- Note methodological risks (e.g., leakage vectors, compute bottlenecks, missing baselines)

**Do NOT write code during planning.** Save the plan document to `tasks/{date-name}/plan.md` and record tasks in the task list target (default: `tasks/{date-name}/todo.md`), where `{date-name}` strictly follows `YYYY-MM-DD-<kebab-case-slug>` (e.g., `2026-12-08-alm-watermark-baseline`).

### Step 2: Identify the Dependency Graph

Map what depends on what across the research pipeline:

```text
Dataset & Split Verification (EDA + Leakage Check)
    │
    ├── DataModule / Preprocessing & Augmentations
    │       │
    │       ├── Baseline Model + Hydra Config
    │       │       │
    │       │       ├── Proposed Method / Architecture Ablation
    │       │       │       │
    │       │       │       └── Multi-Seed Evaluation & Metrics
    │       │       │
    │       │       └── Loss / Training Objective Variant
    │       │
    │       └── Feature / Input Representation Check
    │
    └── Evaluation Harness & Metrics (e.g., EER / Macro F1 / WER)

```

Implementation order follows the dependency graph bottom-up: lock data splits, leakage invariants, and evaluation metrics before tuning models.

### Step 3: Slice Vertically (End-to-End Experimental Milestones)

Instead of writing every dataset loader, then every model variant, then evaluation scripts at the end — build one runnable, verifiable experimental slice at a time:

**Bad (horizontal slicing):**

```text
Task 1: Write all dataset loaders and augmentations
Task 2: Implement 4 model architectures
Task 3: Write training loop and Hydra configs
Task 4: Write evaluation and metric scripts at the end

```

**Good (vertical slicing):**

```text
Task 1: Sanity pipeline (DataModule + simple baseline + 1-batch overfit & fast_dev_run)
Task 2: Reproducible baseline (full split run + evaluation metrics + config/checkpoint SHA-256)
Task 3: Controlled ablation 1 (proposed architectural/augmentation change on identical splits/seeds)
Task 4: Multi-seed evaluation & experiment report in docs/notes/

```

Each vertical slice produces an executable, verifiable result before moving to the next complexity tier.

### Step 4: Write Tasks

Each task follows this structure, whether written to `tasks/{date-name}/todo.md` or an external tracker (see Output Files):

```markdown
## Task [N]: [Short descriptive title]

**Description:** One paragraph explaining what this task accomplishes and its scientific or engineering purpose.

**Acceptance criteria:**
- [ ] [Specific, testable condition or invariant]
- [ ] [Specific, testable condition or invariant]

**Verification:**
- [ ] Static checks pass: [e.g., `pixi run -e dev check <path>`]
- [ ] Tests / dry-run pass: [e.g., `pixi run -e test pytest tests/...` or `trainer.fast_dev_run=True`]
- [ ] Artifact / scientific check: [e.g., no split leakage, expected tensor shapes, metrics/hashes logged]

**Dependencies:** [Task numbers this depends on, or "None"]

**Files likely touched:**
- `src/path/to/module.py`
- `configs/path/to/config.yaml`
- `tests/path/to/test_module.py`

**Estimated scope:** [XS: 1 file | S: 1-2 files | M: 3-5 files | L: 5+ files]

```

### Step 5: Order and Checkpoint

Arrange tasks so that:

1. Foundations and data/split invariants come first
2. Every task leaves the repository and pipeline in a runnable state
3. Verification checkpoints occur after every 2–3 tasks
4. High-risk hypotheses or bottleneck steps run early (fail fast via minimal kill-tests)

Add explicit checkpoints to the task list target:

```markdown
## Checkpoint: After Tasks 1-3
- [ ] Static checks (`ruff` / `pyrefly`) and unit tests pass
- [ ] End-to-end smoke test (`fast_dev_run=True` or single-batch overfit) succeeds without errors
- [ ] No train/val/test leakage or silent config drift introduced
- [ ] Review findings and metrics with human before launching full training

```

## Task Sizing Guidelines

| Size | Files | Scope | Research Example |
| --- | --- | --- | --- |
| **XS** | 1 | Single function, metric, or Hydra config | Add a new loss term or config override |
| **S** | 1-2 | One module + unit test | Implement codec augmentation + shape/determinism test |
| **M** | 3-5 | One vertical experimental slice | Wire DataModule + baseline + fast_dev_run verification |
| **L** | 5-8 | Multi-component pipeline change | Full multi-stage training + evaluation harness |
| **XL** | 8+ | **Too large — break it down further** | — |

If a task is **L** or larger, break it down into smaller tasks. Agents execute **S** and **M** tasks most reliably.

**When to break a task down further:**

* It requires more than one focused session (~2+ hours of work)
* Acceptance criteria require more than 3 bullet points
* It mixes independent concerns (e.g., changing preprocessing *and* changing model architecture in the same task, which prevents clean ablation)
* The title contains "and" (a strong signal it should be two separate tasks)

## Output Files

* **Plan document:** Save to `tasks/{date-name}/plan.md` (where `{date-name}` is `YYYY-MM-DD-<kebab-case-slug>`). Design decisions, hypotheses, risks, and open questions belong here.
* **Task list:** Record tasks and checkpoints in the **task list target** (defined below).

Create `tasks/{date-name}/` if it does not exist.

**Never overwrite an incomplete plan.** Before writing `tasks/{date-name}/plan.md` or `tasks/{date-name}/todo.md`, check whether they already exist and contain unchecked tasks:

* **Same work being replanned** (user asked to revise or extend the active plan) → update the existing files in place.
* **Different work** → **stop and ask.** Unchecked tasks may be mid-execution in another session. Present the conflict and let the user decide whether to finish the old plan, discard it, or choose a new slug.

### Task List Target

* **Default:** `tasks/{date-name}/todo.md` — checklist-style markdown file used by downstream workflows.
* **External tracker:** If `AGENTS.md` or the user specifies GitHub Issues, Jira, or Linear, create one tracker issue per task using the Step 4 fields, link dependencies natively, and record tracker IDs in `tasks/{date-name}/plan.md` instead of duplicating checklists.

## Plan Document Template

```markdown
# Implementation & Experiment Plan: [Feature / Experiment Name]

Source spec / hypothesis: [path to spec, paper note, or concise hypothesis statement]

## Overview
[One paragraph summarizing the goal, target metrics, and expected experimental outcome]

## Architecture & Methodology Decisions
- [Key decision 1 and rationale (log major decisions in `docs/decisions/` if permanent)]
- [Key decision 2 and rationale]

## Task List

### Phase 1: Data & Sanity Foundation
- [ ] Task 1: ...
- [ ] Task 2: ...

### Checkpoint: Foundation
- [ ] Static checks, tests, and data leakage checks pass

### Phase 2: Baseline & Core Method
- [ ] Task 3: ...
- [ ] Task 4: ...

### Checkpoint: Core Method
- [ ] Baseline and method run end-to-end; config/checkpoint SHA-256 recorded

### Phase 3: Evaluation & Documentation
- [ ] Task 5: ...
- [ ] Task 6: ...

### Checkpoint: Complete
- [ ] All acceptance criteria met
- [ ] Results logged in `docs/notes/` and checked against governance checklists
- [ ] Ready for human review

## Risks and Mitigations
| Risk | Impact | Mitigation |
|------|--------|------------|
| [e.g., Speaker/channel leakage across splits] | High | Verify group disjointness before training (`eda` skill) |
| [e.g., Gain disappears on unseen codecs/noise] | Med | Run controlled ablation on held-out degradation set |

## Open Questions
- [Question needing human decision before full compute runs]

```

## Parallelization Opportunities

When multiple agents, GPUs, or sessions are available:

* **Safe to parallelize:** Independent model/hyperparameter ablations once the `DataModule` and Hydra schema are frozen; unit tests for completed modules; baseline literature/code audits (`competitor-analysis`); evaluation/plotting scripts.
* **Must be sequential:** Dataset split generation, preprocessing/normalization changes, shared evaluation metric definitions, and baseline runs that serve as the control benchmark.
* **Needs coordination:** Changes sharing a Hydra config group or tensor batch contract (freeze the schema first, then parallelize).

## Common Rationalizations

| Rationalization | Reality |
| --- | --- |
| "I'll tweak preprocessing and the model together" | Changing two variables at once destroys ablation validity. Separate them into sequential tasks. |
| "I'll figure out the splits and metrics while training" | Unaudited splits and shifting metrics cause silent data leakage and wasted GPU hours. Lock them in Phase 1. |
| "The tasks are obvious" | Explicit tasks surface hidden config dependencies, missing tests, and edge cases. |
| "I can hold the experiment plan in my head" | Context windows are finite. Written plans in `tasks/{date-name}/` survive session compaction and handoffs. |
| "The old `tasks/{date-name}/plan.md` is stale, I'll replace it" | Unchecked tasks may represent active work. Stop and ask before overwriting. |

## Red Flags

* Starting implementation or launching training runs without a written task list
* Overwriting an existing `tasks/{date-name}/plan.md` or `tasks/{date-name}/todo.md` with unchecked items without asking
* Combining data/preprocessing changes and architectural changes in a single task
* Tasks lacking concrete verification steps (linters, tests, `fast_dev_run`, or leakage checks)
* All tasks sized as L or XL
* No checkpoints between data setup, baseline runs, and ablations

## Verification

Before starting implementation, confirm:

* [ ] `{date-name}` uses `YYYY-MM-DD-<kebab-case-slug>` format
* [ ] Every task has explicit acceptance criteria and verification steps
* [ ] Data splits, leakage checks, and baselines precede proposed method ablations
* [ ] Tasks are recorded in `tasks/{date-name}/todo.md` (or the designated tracker) without overwriting incomplete plans
* [ ] Checkpoints separate major experimental phases
* [ ] Governance applicability (`docs/ai-ethics/reforms-framework.md`, `fair-principles.md`, `open-ethics-canvas.md`) is considered for evaluation and artifact steps
* [ ] The human has reviewed and approved the plan

## See Also

Acceptance criteria are per-task and answer "did we build the right thing?". They sit on top of the project-wide Definition of Done, the standing bar every task clears before it counts as done. See `references/definition-of-done.md`.
