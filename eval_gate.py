import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent / "src"))
from cx_builder_readiness.core import *

failures = []
def check(name, cond):
    print(f"{'PASS' if cond else 'FAIL'}: {name}")
    if not cond: failures.append(name)

check("sample checklist not ready (missing evidence + item)",
      not readiness_report(sample_checklist())["ready"])
check("done without evidence cannot bypass readiness",
      not readiness_report([ChecklistItem("ONB-1", "onboarding", "Thing", True, True, "")])["ready"])
ranked = rank_vendors(sample_vendors())
check("security floor disqualifies strongest-on-paper vendor (bypass rejected)",
      ranked[-1]["vendor"] == "Vendor B" and ranked[-1]["disqualified"])
check("stage skipping blocked even with perfect metrics (bypass rejected)",
      not stage_gate("pilot", "scale",
                     {"containment": 0.9, "qa_pass_rate": 1.0, "severe_incidents": 0})["allowed"])
check("absent gate metrics fail closed",
      not stage_gate("pilot", "limited_rollout", {})["allowed"])
check("incomplete trust pack reported",
      not trust_evidence_pack(["qa_summary"])["complete"])
try:
    VendorScore("Vendor X", {"security": 5})
    check("absent vendor criteria rejected", False)
except ValueError:
    check("absent vendor criteria rejected", True)
print("GATE: " + ("PASS" if not failures else f"FAIL {failures}"))
sys.exit(0 if not failures else 1)
