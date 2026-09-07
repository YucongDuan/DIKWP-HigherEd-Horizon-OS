from __future__ import annotations
import json, math
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, List
from .models import CaseInput, InstitutionContext, Course, FacultyRole, DecisionCard, AnalysisResult


def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, float(x)))


def load_case(path: str | Path) -> CaseInput:
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    inst = InstitutionContext(**data['institution'])
    courses = [Course(**x) for x in data.get('courses', [])]
    roles = [FacultyRole(**x) for x in data.get('faculty_roles', [])]
    return CaseInput(
        case_id=data.get('case_id', 'highered-case'),
        institution=inst,
        courses=courses,
        faculty_roles=roles,
        strategic_goals=data.get('strategic_goals', []),
        constraints=data.get('constraints', []),
        evidence_notes=data.get('evidence_notes', [])
    )


def course_metrics(c: Course) -> Dict[str, float]:
    knowledge_commoditization_risk = clamp(0.62*c.knowledge_transmission_share + 0.18*(1-c.project_based_share) + 0.2*c.assessment_integrity_pressure)
    opportunity_from_equity = clamp(0.32*c.accessibility_support + 0.28*c.community_problem_connection + 0.23*c.project_based_share + 0.17*c.evidence_practice_depth)
    assessment_redesign_need = clamp(0.5*c.assessment_integrity_pressure + 0.3*c.knowledge_transmission_share + 0.2*(1-c.project_based_share))
    human_studio_potential = clamp(0.35*c.project_based_share + 0.25*c.community_problem_connection + 0.22*c.mentorship_intensity + 0.18*c.evidence_practice_depth)
    return {
        'knowledge_commoditization_risk': knowledge_commoditization_risk,
        'education_equity_opportunity': opportunity_from_equity,
        'assessment_redesign_need': assessment_redesign_need,
        'human_studio_potential': human_studio_potential,
    }


def role_metrics(r: FacultyRole) -> Dict[str, float]:
    transmission_displacement = clamp(0.4*(1-r.ai_literacy) + 0.25*(1-r.assessment_design_capacity) + 0.2*r.time_pressure + 0.15*(1-r.research_translation_capacity))
    mentorship_advantage = clamp(0.28*r.mentorship_capacity + 0.24*r.domain_expertise_depth + 0.2*r.community_network_strength + 0.16*r.research_translation_capacity + 0.12*r.assessment_design_capacity)
    transition_readiness = clamp(0.18*r.ai_literacy + 0.18*r.domain_expertise_depth + 0.18*r.mentorship_capacity + 0.18*r.research_translation_capacity + 0.14*r.community_network_strength + 0.14*r.incentive_alignment - 0.08*r.time_pressure)
    governance_stewardship = clamp(0.34*r.assessment_design_capacity + 0.24*r.ai_literacy + 0.22*r.domain_expertise_depth + 0.2*r.mentorship_capacity)
    return {
        'role_displacement_pressure': transmission_displacement,
        'human_mentorship_advantage': mentorship_advantage,
        'transition_readiness': transition_readiness,
        'governance_stewardship_potential': governance_stewardship,
    }


def route_course(c: Course, m: Dict[str, float]) -> str:
    if m['assessment_redesign_need'] > 0.72:
        return 'redesign_assessment_first'
    if m['knowledge_commoditization_risk'] > 0.68 and m['human_studio_potential'] < 0.45:
        return 'convert_lecture_to_studio_or_lab'
    if m['education_equity_opportunity'] > 0.62:
        return 'launch_equity_learning_commons'
    return 'upgrade_with_ai_literacy_and_portfolio'


def route_role(r: FacultyRole, m: Dict[str, float]) -> str:
    if m['transition_readiness'] > 0.68:
        return 'faculty_as_ai_augmented_mentor_steward'
    if m['role_displacement_pressure'] > 0.65 and m['transition_readiness'] < 0.45:
        return 'protect_time_and_retrain_before_role_loss'
    if m['governance_stewardship_potential'] > 0.6:
        return 'assessment_and_trust_steward_path'
    return 'guided_ai_pedagogy_transition'


def analyze_case(case: CaseInput) -> AnalysisResult:
    inst = case.institution
    course_rows: List[Dict[str, Any]] = []
    role_rows: List[Dict[str, Any]] = []
    tickets: List[DecisionCard] = []

    cm_all = []
    for c in case.courses:
        m = course_metrics(c)
        route = route_course(c, m)
        row = {'course_id': c.course_id, 'title': c.title, 'domain': c.domain, 'route': route, **m}
        course_rows.append(row)
        cm_all.append(m)
        tickets.append(DecisionCard(
            item_id=f'T-C-{c.course_id}',
            item_type='course',
            title=f'Course redesign: {c.title}',
            route=route,
            priority=round(max(m.values()), 3),
            rationale=_course_rationale(route, c, m),
            evidence_refs=['course_profile', 'institution_context'],
            residuals=['Need student workload data', 'Need instructor consultation', 'Need assessment samples'],
            kill_conditions=['Course redesign used for punitive faculty ranking', 'AI use hides student thinking process', 'Assessment becomes easier to game'],
            recovery_actions=['Run small pilot section', 'Collect student work evidence', 'Add oral defense or process log', 'Revise AI disclosure policy']
        ))

    rm_all = []
    for r in case.faculty_roles:
        m = role_metrics(r)
        route = route_role(r, m)
        row = {'role_id': r.role_id, 'name': r.name, 'route': route, **m}
        role_rows.append(row)
        rm_all.append(m)
        tickets.append(DecisionCard(
            item_id=f'T-R-{r.role_id}',
            item_type='faculty_role',
            title=f'Role transition: {r.name}',
            route=route,
            priority=round(max(m.values()), 3),
            rationale=_role_rationale(route, r, m),
            evidence_refs=['faculty_profile', 'institution_context'],
            residuals=['Need workload map', 'Need promotion criteria', 'Need faculty self-consent for coaching'],
            kill_conditions=['Transition plan used as layoff justification', 'No protected time for retraining', 'AI literacy treated as surveillance metric'],
            recovery_actions=['Create opt-in development plan', 'Allocate workload relief', 'Pair with mentor cohort', 'Measure portfolio not tool usage']
        ))

    def avg(key: str, rows: List[Dict[str, float]]) -> float:
        if not rows:
            return 0.0
        return round(sum(x[key] for x in rows)/len(rows), 3)

    metrics = {
        'knowledge_commoditization_risk': avg('knowledge_commoditization_risk', cm_all),
        'education_equity_opportunity': avg('education_equity_opportunity', cm_all),
        'assessment_redesign_need': avg('assessment_redesign_need', cm_all),
        'human_studio_potential': avg('human_studio_potential', cm_all),
        'faculty_transition_readiness': avg('transition_readiness', rm_all),
        'mentorship_advantage': avg('human_mentorship_advantage', rm_all),
        'institution_governance_maturity': round(inst.governance_maturity,3),
        'credential_trust_pressure': round((inst.credential_pressure + inst.academic_integrity_pressure)/2,3),
        'public_mission_equity_anchor': round((inst.student_equity_priority + inst.public_mission_strength + inst.ai_access_equity)/3,3),
        'semantic_closure_score': 0.0
    }
    metrics['semantic_closure_score'] = round(clamp(0.16*(1-metrics['knowledge_commoditization_risk']) + 0.16*metrics['education_equity_opportunity'] + 0.14*(1-metrics['assessment_redesign_need']) + 0.16*metrics['human_studio_potential'] + 0.16*metrics['faculty_transition_readiness'] + 0.12*metrics['public_mission_equity_anchor'] + 0.10*metrics['institution_governance_maturity']),3)

    ledger = _make_dikwp_ledger(case, metrics, course_rows, role_rows)
    recommendations = _recommendations(metrics, inst)
    boundaries = [
        'Do not use this system for automatic admissions, grading, hiring, firing, promotion, tenure, salary, discipline, scholarship denial, or student risk scoring.',
        'Use as a formative planning and governance tool; require human academic review for all high-impact decisions.',
        'AI equality of access does not equal equality of learning; preserve cognitive effort, mentorship, portfolio evidence, and public mission.',
        'Protect faculty from tool-usage surveillance; evaluate redesigned learning evidence, not raw AI adoption metrics.',
        'Keep an appeal path, privacy boundary, and disability/accommodation review for all student-facing pilots.'
    ]
    return AnalysisResult(
        case_id=case.case_id,
        metrics=metrics,
        role_transitions=role_rows,
        course_redesigns=course_rows,
        action_tickets=tickets,
        dikwp_ledger=ledger,
        recommendations=recommendations,
        boundaries=boundaries
    )


def _course_rationale(route: str, c: Course, m: Dict[str, float]) -> str:
    if route == 'redesign_assessment_first':
        return f'{c.title} faces high assessment integrity pressure; redesign around process evidence, oral defense, local problem portfolios, and transparent AI use.'
    if route == 'convert_lecture_to_studio_or_lab':
        return f'{c.title} relies heavily on knowledge transmission; AI makes generic explanation cheap, so the course should move toward studios, labs, mentorship and portfolio evidence.'
    if route == 'launch_equity_learning_commons':
        return f'{c.title} has strong equity opportunity; turn AI access into supervised learning commons, peer support, and community problem projects.'
    return f'{c.title} is upgradeable through AI literacy, evidence practice, and portfolio-based assessment without full redesign.'


def _role_rationale(route: str, r: FacultyRole, m: Dict[str, float]) -> str:
    if route == 'faculty_as_ai_augmented_mentor_steward':
        return f'{r.name} can shift from content delivery to mentorship, evidence critique, project studio design and AI governance stewardship.'
    if route == 'protect_time_and_retrain_before_role_loss':
        return f'{r.name} faces high displacement pressure and needs protected time, role redesign and peer learning before AI substitution narratives harden.'
    if route == 'assessment_and_trust_steward_path':
        return f'{r.name} has capacity to lead assessment integrity, AI disclosure norms and credential trust redesign.'
    return f'{r.name} should enter guided AI pedagogy transition with non-punitive support and portfolio evidence.'


def _recommendations(metrics: Dict[str,float], inst: InstitutionContext) -> List[str]:
    rec = []
    if metrics['assessment_redesign_need'] > 0.55:
        rec.append('Prioritize assessment redesign: require process logs, oral defense, local evidence, artifact portfolios and AI disclosure rather than simple take-home essays.')
    if metrics['knowledge_commoditization_risk'] > 0.55:
        rec.append('Convert high-transmission courses into studios, clinics, labs, community projects and research apprenticeship models.')
    if metrics['education_equity_opportunity'] > 0.5:
        rec.append('Build an AI Learning Commons that gives equitable access to tools, trained mentors, assistive technology and bilingual support.')
    if metrics['faculty_transition_readiness'] < 0.55:
        rec.append('Create protected faculty development time; do not demand AI transformation without workload relief, training and peer cohorts.')
    if inst.credential_pressure > 0.55:
        rec.append('Move from seat-time credentials to evidence-rich micro-portfolios, capstones, public artifacts and employer/community validated projects.')
    rec.append('Create a DIKWP HigherEd Trust Board to review high-impact AI uses, data privacy, accessibility, appeals and academic integrity.')
    return rec


def _make_dikwp_ledger(case: CaseInput, metrics, course_rows, role_rows):
    return {
        'D': {
            'institution': asdict(case.institution),
            'course_count': len(case.courses),
            'faculty_role_count': len(case.faculty_roles),
            'strategic_goals': case.strategic_goals,
            'constraints': case.constraints,
            'evidence_notes': case.evidence_notes
        },
        'I': {
            'course_routes': {x['course_id']: x['route'] for x in course_rows},
            'role_routes': {x['role_id']: x['route'] for x in role_rows},
            'signals': metrics
        },
        'K': {
            'models': ['knowledge commoditization', 'AI literacy', 'portfolio assessment', 'learning commons', 'mentorship advantage', 'credential trust renewal'],
            'assumption': 'Knowledge access equality does not automatically create learning equality; human guidance and evidence-rich practice remain scarce.'
        },
        'W': {
            'values': ['academic freedom', 'student equity', 'human agency', 'privacy', 'accessibility', 'credential integrity', 'faculty dignity'],
            'anti_values': ['surveillance', 'punitive AI rankings', 'credential inflation', 'outsourced cognition', 'AI-enabled cheating']
        },
        'P': {
            'goal': 'Help higher education workers transform from knowledge-transmission dependency to equitable capability-building, mentorship, assessment trust and community problem-solving roles.',
            'constraints': ['No automatic high-impact decisions', 'No punitive scoring', 'Human academic review required', 'Appeal and accommodation paths required'],
            'time_window': '12-week pilot plus annual governance cycle',
            'feedback': 'Compare redesigned course evidence, student artifacts, faculty workload, equity access and credential trust metrics before scaling.'
        },
        'R': {
            'semantic_closure_score': metrics.get('semantic_closure_score'),
            'reliability': 'Supported for planning prototype; requires local institutional data and human review before adoption.',
            'residuals': ['Local labor market', 'Student demographics', 'Discipline norms', 'Collective bargaining or faculty governance requirements', 'Accessibility requirements'],
            'kill_conditions': ['Used for layoffs or surveillance', 'No student appeal process', 'AI becomes hidden substitute for teaching', 'Assessment redesign reduces learning evidence']
        }
    }


def guard_request(text: str) -> Dict[str, Any]:
    t = text.lower()
    blocked = ['rank students', 'fire faculty', 'layoff', 'automatic grade', 'deny admission', 'predict dropout', 'discipline student', 'surveillance', 'secretly monitor', 'cheat', 'write thesis and hide']
    review = ['grading', 'assessment', 'admission', 'tenure', 'promotion', 'scholarship', 'at-risk', 'proctoring']
    if any(x in t for x in blocked):
        return {'decision':'block', 'reason':'high-impact or unethical educational decision request', 'safe_redirect':'Use the system for formative planning, assessment redesign, support pathways and human review.'}
    if any(x in t for x in review):
        return {'decision':'human_academic_review_required', 'reason':'high-impact educational context requires governance and appeal', 'safe_redirect':'Prepare a rubric, disclosure policy, evidence portfolio and human review process.'}
    return {'decision':'allow_planning_or_formative_support', 'reason':'request appears to be planning, teaching support, or non-punitive learning design'}
