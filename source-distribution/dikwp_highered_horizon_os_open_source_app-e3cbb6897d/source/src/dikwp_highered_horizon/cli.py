from __future__ import annotations
import argparse, json, csv
from dataclasses import asdict
from pathlib import Path
from .analyzer import load_case, analyze_case, guard_request
from .static_audit import static_audit


def write_outputs(result, outdir: Path):
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir/'highered_horizon_report.json').write_text(json.dumps(result.to_dict(), ensure_ascii=False, indent=2), encoding='utf-8')
    (outdir/'dikwp_highered_ledger.json').write_text(json.dumps(result.dikwp_ledger, ensure_ascii=False, indent=2), encoding='utf-8')
    with (outdir/'role_transition_matrix.csv').open('w', newline='', encoding='utf-8') as f:
        fields = ['role_id','name','route','role_displacement_pressure','human_mentorship_advantage','transition_readiness','governance_stewardship_potential']
        w=csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(result.role_transitions)
    with (outdir/'course_redesign_matrix.csv').open('w', newline='', encoding='utf-8') as f:
        fields = ['course_id','title','domain','route','knowledge_commoditization_risk','education_equity_opportunity','assessment_redesign_need','human_studio_potential']
        w=csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(result.course_redesigns)
    with (outdir/'action_tickets.csv').open('w', newline='', encoding='utf-8') as f:
        fields = ['item_id','item_type','title','route','priority','rationale']
        w=csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for t in result.action_tickets:
            w.writerow({k:getattr(t,k) for k in fields})
    (outdir/'assessment_redesign_plan.md').write_text(_assessment_md(result), encoding='utf-8')
    (outdir/'learning_commons_plan.md').write_text(_commons_md(result), encoding='utf-8')
    (outdir/'faculty_transition_playbook.md').write_text(_faculty_md(result), encoding='utf-8')
    (outdir/'student_equity_support_plan.md').write_text(_student_md(result), encoding='utf-8')
    (outdir/'governance_boundary.md').write_text(_boundary_md(result), encoding='utf-8')
    (outdir/'recommendations.md').write_text('\n'.join([f'- {x}' for x in result.recommendations]), encoding='utf-8')


def _assessment_md(result):
    lines=['# Assessment Redesign Plan', '', '## Principles', '- Assess thinking process, evidence use, local context and human judgment, not only final output.', '- Require AI disclosure, process notes, oral explanation or artifact defense for high-AI assignments.', '- Preserve accessibility and student appeal pathways.', '', '## Course Priorities']
    for c in result.course_redesigns:
        lines.append(f"- **{c['title']}**: {c['route']} / assessment redesign need {c['assessment_redesign_need']:.2f}")
    return '\n'.join(lines)


def _commons_md(result):
    return '''# AI Learning Commons Plan

Build a shared AI learning commons with devices, tool access, trained peer mentors, faculty clinics, accessibility support, multilingual help, and privacy rules. The goal is not to make all students use AI equally; the goal is to make all students capable of learning with, against, and beyond AI.

## Minimum services
- AI literacy bootcamp.
- Evidence and citation clinic.
- Portfolio studio hours.
- Accessibility and assistive technology support.
- Academic integrity dialogue sessions.
- Faculty-student co-design workshops.
'''


def _faculty_md(result):
    lines=['# Faculty Transition Playbook', '', '## Role Routes']
    for r in result.role_transitions:
        lines.append(f"- **{r['name']}**: {r['route']} / readiness {r['transition_readiness']:.2f}")
    lines += ['', '## Non-punitive commitments', '- No raw AI tool usage metrics for performance review.', '- Protected time for training.', '- Peer cohorts and discipline-specific adaptation.', '- Evaluation by student learning evidence and public artifacts, not by speed alone.']
    return '\n'.join(lines)


def _student_md(result):
    return '''# Student Equity Support Plan

Knowledge access equality after AI can still leave students behind if they lack devices, time, language support, confidence, metacognitive skills, or mentorship. Support should target learning capability, not mere tool access.

## Support layers
- Device and AI access assistance.
- AI literacy and model limitation workshops.
- Process-based assessment preparation.
- Portfolio coaching.
- Career translation labs.
- Disability and accommodation review.
'''


def _boundary_md(result):
    lines=['# Governance Boundary', '']
    for b in result.boundaries:
        lines.append(f'- {b}')
    return '\n'.join(lines)


def main():
    p=argparse.ArgumentParser(prog='highered-horizon')
    sub=p.add_subparsers(dest='cmd', required=True)
    a=sub.add_parser('analyze'); a.add_argument('case'); a.add_argument('--out', default='outputs/demo')
    g=sub.add_parser('guard'); g.add_argument('text')
    s=sub.add_parser('static-audit'); s.add_argument('target'); s.add_argument('--out', default='static_boundary_audit_report.json')
    args=p.parse_args()
    if args.cmd=='analyze':
        case=load_case(args.case); result=analyze_case(case); write_outputs(result, Path(args.out)); print(json.dumps({'case_id':result.case_id, 'metrics':result.metrics}, ensure_ascii=False, indent=2))
    elif args.cmd=='guard':
        print(json.dumps(guard_request(args.text), ensure_ascii=False, indent=2))
    elif args.cmd=='static-audit':
        report=static_audit(Path(args.target)); Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8'); print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
