try:
    import streamlit as st
except Exception:
    st = None

from pathlib import Path
from .analyzer import load_case, analyze_case

if st:
    st.title('DIKWP HigherEd Horizon OS')
    st.caption('Higher education role transition and equity opportunity planner for the AI era.')
    sample = Path(__file__).resolve().parents[2] / 'examples' / 'sample_highered_equity_case.json'
    case = load_case(sample)
    result = analyze_case(case)
    st.json(result.metrics)
    st.dataframe(result.course_redesigns)
    st.dataframe(result.role_transitions)
