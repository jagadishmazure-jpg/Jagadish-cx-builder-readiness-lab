from dataclasses import dataclass

@dataclass(frozen=True)
class ChecklistItem:
    item_id: str
    category: str      # onboarding | maintenance
    label: str
    required: bool
    done: bool
    evidence: str = ""

    def __post_init__(self):
        if self.category not in ("onboarding", "maintenance"):
            raise ValueError("category must be onboarding or maintenance")
        if not self.item_id or not self.label:
            raise ValueError("item_id and label are required")

def readiness_report(items) -> dict:
    if not items:
        raise ValueError("at least one checklist item is required")
    # Done without evidence does not count for required items (bypass guard).
    missing = []
    for item in items:
        if item.required and not item.done:
            missing.append(f"{item.item_id} ({item.category}): not done - {item.label}")
        elif item.required and item.done and not item.evidence.strip():
            missing.append(f"{item.item_id} ({item.category}): done but no evidence recorded")
    done_count = sum(1 for i in items if i.done and (i.evidence.strip() or not i.required))
    by_category = {}
    for category in ("onboarding", "maintenance"):
        subset = [i for i in items if i.category == category]
        if subset:
            by_category[category] = {
                "items": len(subset),
                "done_with_evidence": sum(1 for i in subset if i.done and i.evidence.strip()),
            }
    return {"ready": not missing, "missing_required": missing,
            "completion": round(done_count / len(items), 3), "by_category": by_category}

VENDOR_CRITERIA = {"security": 0.30, "integration": 0.20, "support": 0.15,
                   "reporting": 0.15, "cost_clarity": 0.20}
SECURITY_FLOOR = 3

@dataclass(frozen=True)
class VendorScore:
    vendor: str        # fictional labels only, e.g. "Vendor A"
    scores: dict       # criterion -> 1..5

    def __post_init__(self):
        if not self.vendor:
            raise ValueError("vendor label is required")
        missing = [c for c in VENDOR_CRITERIA if c not in (self.scores or {})]
        if missing:
            raise ValueError(f"missing vendor criteria: {missing}")
        for criterion, value in self.scores.items():
            if criterion not in VENDOR_CRITERIA:
                raise ValueError(f"unknown criterion: {criterion}")
            if value is None or not 1 <= value <= 5:
                raise ValueError(f"{criterion} must be 1..5")

def evaluate_vendor(vendor: VendorScore) -> dict:
    total = round(sum(vendor.scores[c] * w for c, w in VENDOR_CRITERIA.items()), 2)
    disqualified = vendor.scores["security"] < SECURITY_FLOOR
    return {"vendor": vendor.vendor, "weighted_score": total,
            "disqualified": disqualified,
            "reason": ("security below floor: disqualified however strong the rest"
                       if disqualified else "meets security floor")}

def rank_vendors(vendors):
    if not vendors:
        raise ValueError("at least one vendor is required")
    evaluated = [evaluate_vendor(v) for v in vendors]
    return sorted(evaluated, key=lambda r: (r["disqualified"], -r["weighted_score"]))

STAGES = ("pilot", "limited_rollout", "scale")
STAGE_GATES = {
    "limited_rollout": {"min_containment": 0.40, "min_qa_pass_rate": 0.85, "max_severe_incidents": 0},
    "scale": {"min_containment": 0.55, "min_qa_pass_rate": 0.90, "max_severe_incidents": 0},
}

def stage_gate(current_stage, target_stage, metrics) -> dict:
    if current_stage not in STAGES or target_stage not in STAGES:
        raise ValueError(f"stages must be one of {STAGES}")
    if STAGES.index(target_stage) != STAGES.index(current_stage) + 1:
        return {"allowed": False,
                "reason": f"cannot move {current_stage} -> {target_stage}: stages cannot be skipped or reversed here"}
    gate = STAGE_GATES[target_stage]
    failures = []
    if metrics.get("containment") is None or metrics["containment"] < gate["min_containment"]:
        failures.append(f"containment below {gate['min_containment']}")
    if metrics.get("qa_pass_rate") is None or metrics["qa_pass_rate"] < gate["min_qa_pass_rate"]:
        failures.append(f"QA pass rate below {gate['min_qa_pass_rate']}")
    if metrics.get("severe_incidents") is None or metrics["severe_incidents"] > gate["max_severe_incidents"]:
        failures.append("severe incidents above allowed maximum (or absent)")
    return {"allowed": not failures, "target_stage": target_stage,
            "failures": failures,
            "reason": "all gate metrics pass" if not failures else "; ".join(failures)}

REQUIRED_EVIDENCE = ("pilot_metrics_report", "qa_summary", "security_review",
                     "data_handling_note", "human_escalation_plan", "rollback_plan")

def trust_evidence_pack(provided) -> dict:
    provided = set(provided or ())
    missing = [item for item in REQUIRED_EVIDENCE if item not in provided]
    unknown = sorted(provided - set(REQUIRED_EVIDENCE))
    return {"complete": not missing, "missing": missing, "unknown_items": unknown,
            "provided_count": len(provided & set(REQUIRED_EVIDENCE)),
            "required_count": len(REQUIRED_EVIDENCE)}

def sample_checklist():
    return [
        ChecklistItem("ONB-1", "onboarding", "Knowledge base reviewed and approved", True, True, "KB sign-off note"),
        ChecklistItem("ONB-2", "onboarding", "Identity verification flow tested", True, True, "test run record"),
        ChecklistItem("ONB-3", "onboarding", "Human escalation path staffed", True, True, ""),
        ChecklistItem("MNT-1", "maintenance", "Weekly QA sampling scheduled", True, False),
        ChecklistItem("MNT-2", "maintenance", "Monthly metrics review booked", False, True, "calendar hold"),
    ]

def sample_vendors():
    return [
        VendorScore("Vendor A", {"security": 5, "integration": 4, "support": 4,
                                 "reporting": 4, "cost_clarity": 3}),
        VendorScore("Vendor B", {"security": 2, "integration": 5, "support": 5,
                                 "reporting": 5, "cost_clarity": 5}),
        VendorScore("Vendor C", {"security": 4, "integration": 3, "support": 3,
                                 "reporting": 3, "cost_clarity": 4}),
    ]
