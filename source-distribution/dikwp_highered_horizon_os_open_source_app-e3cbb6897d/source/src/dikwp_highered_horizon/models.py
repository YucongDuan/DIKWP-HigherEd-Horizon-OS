from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional

@dataclass
class Course:
    course_id: str
    title: str
    domain: str
    knowledge_transmission_share: float = 0.5
    project_based_share: float = 0.3
    ai_allowed_level: int = 2
    assessment_integrity_pressure: float = 0.5
    community_problem_connection: float = 0.2
    evidence_practice_depth: float = 0.3
    mentorship_intensity: float = 0.3
    accessibility_support: float = 0.4

@dataclass
class FacultyRole:
    role_id: str
    name: str
    current_work: List[str]
    strengths: List[str]
    constraints: List[str]
    ai_literacy: float = 0.4
    domain_expertise_depth: float = 0.6
    mentorship_capacity: float = 0.4
    research_translation_capacity: float = 0.3
    community_network_strength: float = 0.2
    assessment_design_capacity: float = 0.3
    time_pressure: float = 0.5
    incentive_alignment: float = 0.4

@dataclass
class InstitutionContext:
    institution_name: str
    region: str
    institution_type: str
    student_equity_priority: float = 0.5
    ai_access_equity: float = 0.5
    public_mission_strength: float = 0.5
    employer_connection_strength: float = 0.4
    research_capacity: float = 0.5
    governance_maturity: float = 0.3
    budget_pressure: float = 0.5
    credential_pressure: float = 0.5
    academic_integrity_pressure: float = 0.5

@dataclass
class CaseInput:
    case_id: str
    institution: InstitutionContext
    courses: List[Course]
    faculty_roles: List[FacultyRole]
    strategic_goals: List[str] = field(default_factory=list)
    constraints: List[str] = field(default_factory=list)
    evidence_notes: List[str] = field(default_factory=list)

@dataclass
class DecisionCard:
    item_id: str
    item_type: str
    title: str
    route: str
    priority: float
    rationale: str
    evidence_refs: List[str]
    residuals: List[str]
    kill_conditions: List[str]
    recovery_actions: List[str]

@dataclass
class AnalysisResult:
    case_id: str
    metrics: Dict[str, float]
    role_transitions: List[Dict[str, Any]]
    course_redesigns: List[Dict[str, Any]]
    action_tickets: List[DecisionCard]
    dikwp_ledger: Dict[str, Any]
    recommendations: List[str]
    boundaries: List[str]

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['action_tickets'] = [asdict(t) for t in self.action_tickets]
        return data
