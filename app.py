"""Interactive Streamlit UI for penaltyblog match prediction."""
import numpy as np
import pandas as pd
import streamlit as st

import penaltyblog as pb

st.set_page_config(page_title="Penalty Blog Predictor", layout="wide")
st.title("⚽ Penalty Blog — تدريب وتنبؤ المباريات")

st.sidebar.header("البيانات")
uploaded = st.sidebar.file_uploader("CSV (أعمدة: home,away,goals_home,goals_away)", type=["csv"])
use_live = st.sidebar.checkbox("جلب بيانات حديثة (Football-Data.co.uk)", value=False)
if use_live:
    comp = st.sidebar.selectbox("الدوري", ["ENG Premier League", "ESP La Liga", "GER Bundesliga", "ITA Serie A", "FRA Ligue 1"])
    season = st.sidebar.selectbox("الموسم", ["2024-2025", "2023-2024", "2022-2023"])
    with st.spinner("جاري جلب البيانات..."):
        try:
            d = pb.scrapers.FootballData(comp, season)
            raw = d.get_fixtures().reset_index(drop=True)
            gh = "fthg" if "fthg" in raw.columns else "goals_home"
            ga = "ftag" if "ftag" in raw.columns else "goals_away"
            df = pd.DataFrame({
                "home": raw["team_home"],
                "away": raw["team_away"],
                "goals_home": raw[gh],
                "goals_away": raw[ga],
            }).dropna()
            df["goals_home"] = df["goals_home"].astype(int)
            df["goals_away"] = df["goals_away"].astype(int)
            st.sidebar.success(f"{len(df)} مباراة")
        except Exception as e:
            st.sidebar.error(str(e))
            df = None
elif uploaded:
    df = pd.read_csv(uploaded)
else:
    st.sidebar.info("استخدام بيانات تجريبية")
    rng = np.random.default_rng(7)
    teams = ["Arsenal", "Chelsea", "Liverpool", "Man City", "Spurs", "Everton", "West Ham", "Newcastle"]
    rows = []
    for h in teams:
        for a in teams:
            if h == a:
                continue
            rows.append({"home": h, "away": a,
                         "goals_home": int(rng.poisson(1.5)),
                         "goals_away": int(rng.poisson(1.1))})
    df = pd.DataFrame(rows)

if df is None or len(df) == 0:
    st.error("لا توجد بيانات. تحقق من الاتصال أو ارفع CSV.")
    st.stop()
st.subheader("البيانات")
st.dataframe(df.head(20), use_container_width=True)
st.caption(f"{len(df)} مباراة")

model_type = st.sidebar.selectbox("النموذج", ["Dixon-Coles", "Poisson", "Bivariate Poisson"])
if st.button("تدريب النموذج"):
    with st.spinner("جاري التدريب..."):
        common = dict(goals_home=df["goals_home"], goals_away=df["goals_away"],
                      teams_home=df["home"], teams_away=df["away"])
        if model_type == "Dixon-Coles":
            m = pb.models.DixonColesGoalModel(**common)
        elif model_type == "Poisson":
            m = pb.models.PoissonGoalModel(**common)
        else:
            m = pb.models.BivariatePoissonGoalModel(**common)
        m.fit()
        st.session_state["model"] = m
    st.success(f"تم تدريب {model_type}. AIC={m.aic:.2f}  LL={m.loglikelihood:.2f}")

if "model" in st.session_state:
    m = st.session_state["model"]
    teams = sorted(m.teams)
    c1, c2 = st.columns(2)
    home = c1.selectbox("الفريق المضيف", teams, index=0)
    away = c2.selectbox("الفريق الضيف", teams, index=1)
    if home != away:
        p = m.predict(home, away)
        st.subheader(f"{home} vs {away}")
        hda = p.home_draw_away
        col = st.columns(3)
        col[0].metric("فوز المضيف", f"{hda[0]*100:.1f}%")
        col[1].metric("تعادل", f"{hda[1]*100:.1f}%")
        col[2].metric("فوز الضيف", f"{hda[2]*100:.1f}%")
        # --- أسواق إضافية ---
        st.markdown("#### أسواق النتيجة")
        c = st.columns(4)
        c[0].metric("BTTS نعم", f"{p.btts_yes*100:.1f}%")
        c[1].metric("BTTS لا", f"{p.btts_no*100:.1f}%")
        c[2].metric("Double Chance 1X", f"{p.double_chance_1x*100:.1f}%")
        c[3].metric("Double Chance X2", f"{p.double_chance_x2*100:.1f}%")
        c = st.columns(4)
        c[0].metric("Over 1.5", f"{p.total_goals('over', 1.5)*100:.1f}%")
        c[1].metric("Over 2.5", f"{p.total_goals('over', 2.5)*100:.1f}%")
        c[2].metric("Over 3.5", f"{p.total_goals('over', 3.5)*100:.1f}%")
        c[3].metric("Draw No Bet (1)", f"{p.draw_no_bet_home*100:.1f}%")

        # --- Asian Handicap ---
        st.markdown("#### Asian Handicap (المضيف)")
        ah = st.columns(5)
        for i, line in enumerate([-1.5, -1.0, -0.5, 0.0, 0.5]):
            ah[i].metric(f"{line:+g}", f"{p.asian_handicap('home', line)*100:.1f}%")
        st.markdown("#### Asian Handicap (الضيف)")
        ah2 = st.columns(5)
        for i, line in enumerate([-0.5, 0.0, 0.5, 1.0, 1.5]):
            ah2[i].metric(f"{line:+g}", f"{p.asian_handicap('away', line)*100:.1f}%")

        # --- جدول النتائج الدقيقة ---
        st.markdown("#### احتمالات النتيجة الدقيقة (%)")
        max_goals = 6
        grid = np.array([[p.exact_score(gh, ga) * 100 for ga in range(max_goals + 1)]
                         for gh in range(max_goals + 1)])
        st.dataframe(
            pd.DataFrame(
                np.round(grid, 1),
                index=[f"{i}" for i in range(max_goals + 1)],
                columns=[f"{j}" for j in range(max_goals + 1)],
            ).style.format("{:.1f}").background_gradient(cmap="Greens", axis=None),
            use_container_width=True,
        )
        st.caption("الصفوف = أهداف المضيف، الأعمدة = أهداف الضيف")

        # --- متوقعات الأهداف ---
        st.markdown("#### متوقعات الأهداف")
        dist_h = p.home_goal_distribution()
        dist_a = p.away_goal_distribution()
        goals = np.arange(len(dist_h))
        st.write(f"**{home}:** {float((dist_h * goals).sum()):.2f} هدف متوقع | "
                 f"**{away}:** {float((dist_a * goals).sum()):.2f} هدف متوقع | "
                 f"**الإجمالي:** {float((dist_h * goals).sum() + (dist_a * goals).sum()):.2f}")
        st.write("Expected points (home/away):", round(p.expected_points_home(), 3), "/", round(p.expected_points_away(), 3))

        with st.expander("توزيع الأهداف (المضيف)"):
            st.bar_chart(pd.DataFrame({"أهداف": dist_h}))
        with st.expander("توزيع الأهداف (الضيف)"):
            st.bar_chart(pd.DataFrame({"أهداف": dist_a}))
        with st.expander("params"):
            st.json({k: float(v) for k, v in m.params.items()})
    else:
        st.warning("اختر فريقين مختلفين")
else:
    st.info("درّب النموذج أولاً (زر التدريب في الشريط الجانبي)")
