# CX Builder Readiness Lab

By Aventure Cloud

## Recruiter summary

Onboarding and maintenance readiness checklist, vendor evaluation scoring with a security disqualifier, pilot-to-scale stage gates that cannot be skipped, and a trust evidence pack completeness check for fictional NorthHarvest Care. Offline, deterministic, standard library only, fictional NorthHarvest Care data. 21 tests.

## Architecture

```mermaid
flowchart LR
  Checklist[Onboarding + maintenance checklist] --> Ready{Required items done with evidence?}
  Vendors[Vendor scoring] --> Security{Security floor}
  Pilot[Pilot metrics] --> Gates[Stage gates: pilot to limited to scale]
  Ready --> Pack[Trust evidence pack]
  Security --> Pack
  Gates --> Pack
```

## How it works

Core logic lives in `src/cx_builder_readiness/core.py` as small dataclasses and pure functions. `demo.py` prints a worked example; `eval_gate.py` checks real behaviour including bypass, reject, and absent-input cases and exits non-zero on failure. Knowledge notes are in `knowledge/`.

## Real run output

`python3 demo.py`:

```text
NorthHarvest Care (fictional) builder readiness
Ready: False completion: 0.6
  missing: ONB-3 (onboarding): done but no evidence recorded
  missing: MNT-1 (maintenance): not done - Weekly QA sampling scheduled
Vendor ranking (fictional labels):
  Vendor A: score=4.1 disqualified=False - meets security floor
  Vendor C: score=3.5 disqualified=False - meets security floor
  Vendor B: score=4.1 disqualified=True - security below floor: disqualified however strong the rest
Pilot -> limited: {'allowed': True, 'target_stage': 'limited_rollout', 'failures': [], 'reason': 'all gate metrics pass'}
Pilot -> scale (skip attempt): {'allowed': False, 'reason': 'cannot move pilot -> scale: stages cannot be skipped or reversed here'}
Trust evidence pack: {'complete': False, 'missing': ['data_handling_note', 'human_escalation_plan', 'rollback_plan'], 'unknown_items': [], 'provided_count': 3, 'required_count': 6}
```

`python3 eval_gate.py`:

```text
PASS: sample checklist not ready (missing evidence + item)
PASS: done without evidence cannot bypass readiness
PASS: security floor disqualifies strongest-on-paper vendor (bypass rejected)
PASS: stage skipping blocked even with perfect metrics (bypass rejected)
PASS: absent gate metrics fail closed
PASS: incomplete trust pack reported
PASS: absent vendor criteria rejected
GATE: PASS
```

## How to run

```bash
python3 demo.py
python3 eval_gate.py
python3 -m pytest -q   # with PYTHONPATH=src, or uv run --with pytest python -m pytest -q
```

## Honest limits

Checklists, scores, and gates are deterministic teaching models with fictional vendor labels. Real readiness needs observed operations, contracts, and security review. Nothing is deployed.
