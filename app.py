"""Titanic EDA dashboard.

Run with:  streamlit run app.py
Reads the cleaned data exported by eda.ipynb (data/titanic_clean.csv).
"""
import pandas as pd
import plotly.express as px
import streamlit as st

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
SURV_COLORS = {"No": ORANGE, "Yes": BLUE}
CLASS_ORDER = ["First", "Second", "Third"]
AGE_ORDER = ["Child (0-12)", "Teen (13-18)", "Young adult (19-35)", "Adult (36-60)", "Senior (60+)"]

st.set_page_config(page_title="Titanic EDA Dashboard", page_icon="🚢", layout="wide")


@st.cache_data
def load_data(path="data/titanic_clean.csv"):
    return pd.read_csv(path)


df = load_data()

# ---------------- Sidebar filters ----------------
st.sidebar.header("Filters")
sexes = st.sidebar.multiselect("Sex", sorted(df.sex.unique()), default=sorted(df.sex.unique()))
classes = st.sidebar.multiselect("Passenger class", CLASS_ORDER, default=CLASS_ORDER)
ports = st.sidebar.multiselect("Port of embarkation", sorted(df.embark_town.unique()),
                               default=sorted(df.embark_town.unique()))
age_min, age_max = float(df.age.min()), float(df.age.max())
age_range = st.sidebar.slider("Age range (years)", age_min, age_max, (age_min, age_max), step=1.0)

f = df[
    df.sex.isin(sexes)
    & df["class"].isin(classes)
    & df.embark_town.isin(ports)
    & df.age.between(*age_range)
]

st.sidebar.markdown("---")
st.sidebar.caption(f"Showing **{len(f)}** of {len(df)} passengers")

# ---------------- Header & KPIs ----------------
st.title("🚢 Titanic Passenger Dashboard")
st.markdown("Interactive view of the cleaned Titanic dataset produced in `eda.ipynb`. "
            "Use the filters on the left to explore who survived.")

if f.empty:
    st.warning("No passengers match the selected filters. Widen the filters to see results.")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Passengers", f"{len(f):,}")
k2.metric("Survival rate", f"{f.survived.mean():.1%}",
          delta=f"{(f.survived.mean() - df.survived.mean()) * 100:+.1f} pts vs all")
k3.metric("Median age", f"{f.age.median():.0f} yrs")
k4.metric("Median fare", f"£{f.fare_original.median():.2f}")

# ---------------- Charts ----------------
tab1, tab2, tab3, tab4 = st.tabs(["Survival", "Demographics", "Fares", "Data"])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        g = f.groupby(["class", "survived_label"]).size().reset_index(name="count")
        fig = px.bar(g, x="class", y="count", color="survived_label", barmode="group", text="count",
                     category_orders={"class": CLASS_ORDER, "survived_label": ["No", "Yes"]},
                     color_discrete_map=SURV_COLORS,
                     labels={"class": "Passenger class", "count": "Passengers", "survived_label": "Survived"},
                     title="Survival count by class")
        st.plotly_chart(fig, width="stretch")
    with c2:
        rate = f.groupby("sex").survived.mean().reset_index()
        rate["survived"] *= 100
        fig = px.bar(rate, x="sex", y="survived", text=rate.survived.round(1).astype(str) + "%",
                     color_discrete_sequence=[BLUE],
                     labels={"sex": "Sex", "survived": "Survival rate (%)"},
                     title="Survival rate by sex")
        fig.update_yaxes(range=[0, 100])
        st.plotly_chart(fig, width="stretch")

    rate = (f.groupby("age_group").survived.mean() * 100).reindex(AGE_ORDER).dropna().reset_index()
    fig = px.bar(rate, x="age_group", y="survived", text=rate.survived.round(1).astype(str) + "%",
                 color_discrete_sequence=[AQUA],
                 labels={"age_group": "Age group", "survived": "Survival rate (%)"},
                 title="Survival rate by age group")
    fig.update_yaxes(range=[0, 100])
    st.plotly_chart(fig, width="stretch")

with tab2:
    c1, c2 = st.columns(2)
    with c1:
        fig = px.histogram(f, x="age", nbins=30, color_discrete_sequence=[BLUE],
                           labels={"age": "Age (years)"}, title="Age distribution")
        fig.update_layout(yaxis_title="Passengers", bargap=0.05)
        st.plotly_chart(fig, width="stretch")
    with c2:
        g = f.groupby(["family_size", "survived_label"]).size().reset_index(name="count")
        fig = px.bar(g, x="family_size", y="count", color="survived_label",
                     category_orders={"survived_label": ["No", "Yes"]}, color_discrete_map=SURV_COLORS,
                     labels={"family_size": "Family size (incl. self)", "count": "Passengers",
                             "survived_label": "Survived"},
                     title="Family size and survival")
        st.plotly_chart(fig, width="stretch")

with tab3:
    c1, c2 = st.columns(2)
    with c1:
        fig = px.box(f, x="class", y="fare_original", color="survived_label",
                     category_orders={"class": CLASS_ORDER, "survived_label": ["No", "Yes"]},
                     color_discrete_map=SURV_COLORS,
                     labels={"class": "Passenger class", "fare_original": "Fare (£)", "survived_label": "Survived"},
                     title="Fare by class and survival")
        st.plotly_chart(fig, width="stretch")
    with c2:
        fig = px.scatter(f, x="age", y="fare_original", color="survived_label", symbol="survived_label",
                         opacity=0.75, category_orders={"survived_label": ["No", "Yes"]},
                         color_discrete_map=SURV_COLORS, hover_data=["sex", "class", "embark_town"],
                         labels={"age": "Age (years)", "fare_original": "Fare (£)", "survived_label": "Survived"},
                         title="Age vs fare")
        st.plotly_chart(fig, width="stretch")

with tab4:
    st.dataframe(f, width="stretch", hide_index=True)
    st.download_button("Download filtered data (CSV)", f.to_csv(index=False).encode(),
                       file_name="titanic_filtered.csv", mime="text/csv")

st.caption("Data: seaborn-data Titanic dataset, cleaned in eda.ipynb "
           "(duplicates removed, ages imputed by sex/class median, IQR outlier capping).")
