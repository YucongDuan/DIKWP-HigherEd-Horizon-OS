from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from dikwp_highered_horizon.analyzer import load_case, analyze_case, guard_request
from dikwp_highered_horizon.static_audit import static_audit


def test_analyze_sample():
    case=load_case(ROOT/'examples'/'sample_highered_equity_case.json')
    res=analyze_case(case)
    assert res.metrics['semantic_closure_score'] > 0
    assert len(res.course_redesigns) == 4
    assert len(res.role_transitions) == 3
    assert any(t.route == 'redesign_assessment_first' for t in res.action_tickets)


def test_guard_blocks_punitive_use():
    res=guard_request('rank students and fire faculty based on AI usage')
    assert res['decision'] == 'block'


def test_static_audit_passes():
    report=static_audit(ROOT/'src')
    assert report['pass'] is True
