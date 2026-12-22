import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent / "src"))
from cx_builder_readiness.core import *

print("NorthHarvest Care (fictional) builder readiness")
report = readiness_report(sample_checklist())
print("Ready:", report["ready"], "completion:", report["completion"])
for missing in report["missing_required"]:
    print("  missing:", missing)
print("Vendor ranking (fictional labels):")
for v in rank_vendors(sample_vendors()):
    print(f"  {v['vendor']}: score={v['weighted_score']} disqualified={v['disqualified']} - {v['reason']}")
print("Pilot -> limited:", stage_gate("pilot", "limited_rollout",
      {"containment": 0.45, "qa_pass_rate": 0.9, "severe_incidents": 0}))
print("Pilot -> scale (skip attempt):", stage_gate("pilot", "scale",
      {"containment": 0.9, "qa_pass_rate": 1.0, "severe_incidents": 0}))
print("Trust evidence pack:", trust_evidence_pack(
      ["pilot_metrics_report", "qa_summary", "security_review"]))
