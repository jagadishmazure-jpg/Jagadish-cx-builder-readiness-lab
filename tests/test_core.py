import pytest
from cx_builder_readiness.core import *

def test_readiness_missing_required():
    r = readiness_report(sample_checklist())
    assert not r["ready"]
    assert any("ONB-3" in m for m in r["missing_required"])
    assert any("MNT-1" in m for m in r["missing_required"])
def test_done_without_evidence_does_not_count():
    # Bypass attempt: ticking done with no evidence must not pass readiness.
    items = [ChecklistItem("ONB-1", "onboarding", "Thing", True, True, "")]
    r = readiness_report(items)
    assert not r["ready"] and "no evidence" in r["missing_required"][0]
def test_ready_when_required_done_with_evidence():
    items = [ChecklistItem("ONB-1", "onboarding", "Thing", True, True, "record"),
             ChecklistItem("MNT-1", "maintenance", "Other", False, False)]
    assert readiness_report(items)["ready"]
def test_readiness_by_category():
    r = readiness_report(sample_checklist())
    assert r["by_category"]["onboarding"]["items"] == 3
    assert r["by_category"]["maintenance"]["items"] == 2
def test_empty_checklist_rejected():
    with pytest.raises(ValueError): readiness_report([])
def test_bad_category_rejected():
    with pytest.raises(ValueError): ChecklistItem("X", "party", "Label", True, False)
def test_vendor_weighted_score():
    r = evaluate_vendor(sample_vendors()[0])
    assert r["weighted_score"] == 4.1 and not r["disqualified"]
def test_security_floor_disqualifies():
    r = evaluate_vendor(sample_vendors()[1])
    assert r["disqualified"] and "security" in r["reason"]
def test_cheap_strong_vendor_cannot_bypass_security():
    ranked = rank_vendors(sample_vendors())
    assert ranked[0]["vendor"] == "Vendor A"
    assert ranked[-1]["vendor"] == "Vendor B"
def test_vendor_missing_criterion_rejected():
    with pytest.raises(ValueError): VendorScore("Vendor X", {"security": 5})
def test_vendor_absent_score_rejected():
    scores = {c: 4 for c in VENDOR_CRITERIA}; scores["security"] = None
    with pytest.raises(ValueError): VendorScore("Vendor X", scores)
def test_stage_gate_pass():
    r = stage_gate("pilot", "limited_rollout",
                   {"containment": 0.45, "qa_pass_rate": 0.9, "severe_incidents": 0})
    assert r["allowed"]
def test_stage_gate_metric_failure():
    r = stage_gate("pilot", "limited_rollout",
                   {"containment": 0.2, "qa_pass_rate": 0.9, "severe_incidents": 0})
    assert not r["allowed"] and r["failures"]
def test_cannot_skip_stage():
    # Bypass attempt: pilot straight to scale with perfect metrics.
    r = stage_gate("pilot", "scale",
                   {"containment": 0.9, "qa_pass_rate": 1.0, "severe_incidents": 0})
    assert not r["allowed"] and "skipped" in r["reason"]
def test_absent_metrics_fail_gate():
    r = stage_gate("pilot", "limited_rollout", {})
    assert not r["allowed"] and len(r["failures"]) == 3
def test_severe_incident_blocks_scale():
    r = stage_gate("limited_rollout", "scale",
                   {"containment": 0.7, "qa_pass_rate": 0.95, "severe_incidents": 1})
    assert not r["allowed"]
def test_unknown_stage_rejected():
    with pytest.raises(ValueError): stage_gate("idea", "pilot", {})
def test_evidence_pack_complete():
    r = trust_evidence_pack(REQUIRED_EVIDENCE)
    assert r["complete"] and r["missing"] == []
def test_evidence_pack_missing_items():
    r = trust_evidence_pack(["pilot_metrics_report", "qa_summary"])
    assert not r["complete"] and "security_review" in r["missing"]
    assert r["provided_count"] == 2
def test_evidence_pack_absent_and_unknown():
    assert trust_evidence_pack(None)["complete"] is False
    assert trust_evidence_pack(list(REQUIRED_EVIDENCE) + ["shiny_brochure"])["unknown_items"] == ["shiny_brochure"]
def test_vendor_criteria_weights_sum():
    assert round(sum(VENDOR_CRITERIA.values()), 6) == 1.0
