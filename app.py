"""Streamlit 웹 UI: 채용 공고 기반 역량 분석 및 학습 로드맵 생성기."""

import streamlit as st
from src.agents import CareerRoadmapOrchestrator

st.set_page_config(
    page_title="채용 공고 역량 분석",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background-color: #FAF8F2;
    }
    .block-container {
        padding-top: 2.5rem;
        padding-bottom: 3rem;
        max-width: 1040px;
    }
    .top-banner {
        background-color: #F6C945;
        padding: 26px 30px;
        border-radius: 18px;
        margin-bottom: 22px;
        color: #2D2A26;
    }
    .page-title {
        font-size: 1.75rem;
        font-weight: 800;
        color: #2D2A26;
        margin-bottom: 4px;
        letter-spacing: -0.02em;
    }
    .page-desc {
        font-size: 0.94rem;
        color: #44403C;
        margin: 0;
    }
    .section-label {
        font-size: 1.05rem;
        font-weight: 700;
        color: #2D2A26;
        margin-top: 1.8rem;
        margin-bottom: 0.75rem;
    }
    .kpi-row {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 14px;
        margin-top: 1rem;
        margin-bottom: 1rem;
    }
    .kpi-box {
        background: #FFFFFF;
        border: 1px solid #EFECE4;
        border-radius: 14px;
        padding: 16px 20px;
    }
    .kpi-name {
        font-size: 0.82rem;
        color: #78716C;
        margin-bottom: 4px;
    }
    .kpi-num {
        font-size: 1.65rem;
        font-weight: 800;
        color: #2D2A26;
    }
    .tag {
        display: inline-block;
        padding: 5px 12px;
        margin: 3px 5px 3px 0;
        border-radius: 999px;
        font-size: 0.84rem;
        font-weight: 600;
        background-color: #F5F3EE;
        color: #44403C;
    }
    .tag-yellow {
        background-color: #FEF3C7;
        color: #92400E;
    }
    .week-card {
        background: #FFFFFF;
        border: 1px solid #EFECE4;
        border-left: 5px solid #F6C945;
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 12px;
    }
    .week-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 6px;
    }
    .week-title {
        font-size: 1rem;
        font-weight: 700;
        color: #2D2A26;
    }
    .week-hours {
        background-color: #FEF3C7;
        color: #92400E;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 700;
    }
    .week-goal {
        font-size: 0.9rem;
        color: #57534E;
        margin-bottom: 8px;
    }
    .week-res {
        font-size: 0.86rem;
        color: #44403C;
        margin: 2px 0;
    }
    div.stButton > button[kind="primary"] {
        background-color: #F6C945;
        color: #2D2A26;
        border: none;
        border-radius: 10px;
        padding: 0.65rem 1.2rem;
        font-weight: 700;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #EAB308;
        color: #2D2A26;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_tags(items, cls="tag"):
    if not items:
        st.caption("해당 항목 없음")
        return
    html = "".join(f'<span class="tag {cls}">{item}</span>' for item in items)
    st.markdown(html, unsafe_allow_html=True)


st.markdown(
    """
    <div class="top-banner">
        <div class="page-title">채용 공고 역량 분석 및 학습 로드맵</div>
        <p class="page-desc">지원하려는 공고와 현재 보유 역량을 입력하면 부족한 역량을 정리해 드립니다.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.container(border=True):
    col1, col2 = st.columns(2, gap="large")
    with col1:
        jd_text = st.text_area(
            "채용 공고",
            value="",
            placeholder="채용 공고 내용을 붙여넣어 주세요.",
            height=240,
        )
    with col2:
        default_profile = (
            "희망 직무 : \n"
            "가능 언어 : \n"
            "프레임워크 / 라이브러리 : \n"
            "데이터베이스 / 인프라 : \n"
            "프로젝트 이력 : \n"
            "자격증 / 기타 경험 : "
        )
        user_profile = st.text_area("보유 역량 및 이력", value=default_profile, height=240)

    analyze_clicked = st.button("분석하기", type="primary", use_container_width=True)

if analyze_clicked:
    if not jd_text.strip() or not user_profile.strip():
        st.warning("채용 공고와 보유 역량을 모두 입력해 주세요.")
    else:
        with st.spinner("분석 중입니다..."):
            orchestrator = CareerRoadmapOrchestrator()
            result = orchestrator.run(jd_text=jd_text, user_profile=user_profile)

        rate = result.gap_analysis.get("match_rate", 0)
        missing_req_cnt = len(result.gap_analysis.get("missing_required", []))
        total_weeks = result.roadmap.get("total_weeks", 0)

        st.markdown(
            f"""
            <div class="kpi-row">
                <div class="kpi-box">
                    <div class="kpi-name">역량 일치율</div>
                    <div class="kpi-num">{rate}%</div>
                </div>
                <div class="kpi-box">
                    <div class="kpi-name">부족한 필수 역량</div>
                    <div class="kpi-num">{missing_req_cnt}개</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="section-label">공고 분석</div>', unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown(f"**목표 직무:** {result.jd_analysis.get('role', '-')}")
            if result.jd_analysis.get("summary"):
                st.caption(result.jd_analysis.get("summary"))
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**필수 역량**")
                render_tags(result.jd_analysis.get("required_skills", []), "tag-yellow")
            with c2:
                st.markdown("**우대 역량**")
                render_tags(result.jd_analysis.get("preferred_skills", []), "tag")

        st.markdown('<div class="section-label">역량 갭 분석</div>', unsafe_allow_html=True)
        with st.container(border=True):
            safe_rate = min(max(rate, 0), 100)
            st.markdown(
                f"""
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                    <span style="font-weight:700; color:#2D2A26; font-size:0.95rem;">직무 역량 일치율</span>
                    <span style="font-weight:800; color:#92400E; font-size:1.15rem;">{safe_rate}%</span>
                </div>
                <div style="width:100%; height:14px; background-color:#F3F0E6; border-radius:999px; overflow:hidden; margin-bottom:10px;">
                    <div style="width:{safe_rate}%; height:100%; background-color:#F6C945; border-radius:999px;"></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.caption(result.gap_analysis.get("analysis_summary", ""))
            st.divider()
            g1, g2, g3 = st.columns(3)
            with g1:
                st.markdown("**보유 역량**")
                for s in result.gap_analysis.get("matched_skills", []):
                    st.markdown(f"- {s}")
            with g2:
                st.markdown("**부족한 필수 역량**")
                for s in result.gap_analysis.get("missing_required", []):
                    st.markdown(f"- {s}")
            with g3:
                st.markdown("**부족한 우대 역량**")
                for s in result.gap_analysis.get("missing_preferred", []):
                    st.markdown(f"- {s}")

        st.markdown(f'<div class="section-label">학습 로드맵 ({total_weeks}주)</div>', unsafe_allow_html=True)
        for item in result.roadmap.get("weekly_plan", []):
            res_html = "".join(f'<div class="week-res">· {r}</div>' for r in item.get("resources", []))
            st.markdown(
                f"""
                <div class="week-card">
                    <div class="week-top">
                        <span class="week-title">{item.get('week')} · {item.get('focus_skill')}</span>
                    </div>
                    <div class="week-goal">{item.get('goal', '')}</div>
                    {res_html}
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown('<div class="section-label">맞춤형 면접 예상 질문 & 답변 가이드</div>', unsafe_allow_html=True)
        for idx, q in enumerate(result.interview_guide, start=1):
            cat = q.get("category", "면접 질문")
            with st.container(border=True):
                st.markdown(f"**Q{idx}. [{cat}] {q.get('question', '')}**")
                if q.get("intent"):
                    st.caption(f"질문 의도: {q.get('intent')}")
                st.markdown(f"**답변 가이드:** {q.get('answer_tip', '')}")

st.markdown('<div class="section-label">채용 공고 사이트</div>', unsafe_allow_html=True)
with st.container(border=True):
    site_cols = st.columns(3)
    with site_cols[0]:
        st.markdown("- [원티드 (Wanted)](https://www.wanted.co.kr)")
        st.markdown("- [점핏 (Jumpit)](https://www.jumpit.co.kr)")
    with site_cols[1]:
        st.markdown("- [사람인 (Saramin)](https://www.saramin.co.kr)")
        st.markdown("- [잡코리아 (JobKorea)](https://www.jobkorea.co.kr)")
    with site_cols[2]:
        st.markdown("- [프로그래머스 (Programmers)](https://career.programmers.co.kr)")
        st.markdown("- [링크드인 (LinkedIn)](https://www.linkedin.com/jobs)")
