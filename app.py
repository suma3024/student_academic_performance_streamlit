from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


DATA_FILE = Path(__file__).with_name("cleaned_student_academic_performance.csv")
REQUIRED_COLUMNS = {
    "Student_ID",
    "Department",
    "Semester",
    "Gender",
    "Attendance_Percentage",
    "Study_Hours_Per_Day",
    "Average_Score",
    "Final_Result",
}

st.set_page_config(
    page_title="Student Academic Performance",
    page_icon="📘",
    layout="wide",
)

st.markdown(
    """
    <style>
      .block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
      [data-testid="stMetric"] {
        background: var(--secondary-background-color);
        border: 1px solid var(--border-color);
        padding: 16px 18px; border-radius: 12px;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


def style_chart(chart):
    """Match Plotly chart backgrounds and labels to the selected app theme."""
    dark = st.context.theme.type == "dark"
    panel = "#152238" if dark else "#ffffff"
    text = "#E7EEF8" if dark else "#182638"
    title = "#F4F8FC" if dark else "#17365d"
    grid = "#293A52" if dark else "#e3eaf1"
    chart.update_layout(
        template="plotly_dark" if dark else "plotly_white",
        paper_bgcolor=panel,
        plot_bgcolor=panel,
        font=dict(color=text, family="Arial, sans-serif"),
        title_font=dict(color=title, size=18),
        margin=dict(l=12, r=12, t=56, b=12),
        legend=dict(font=dict(color=text)),
    )
    chart.update_xaxes(
        gridcolor=grid, linecolor=grid, zerolinecolor=grid
    )
    chart.update_yaxes(
        gridcolor=grid, linecolor=grid, zerolinecolor=grid
    )
    return chart


def chart_colors():
    """Return high-contrast colors for the currently selected theme."""
    if st.context.theme.type == "dark":
        return {"department": "#2DD4BF", "histogram": "#60A5FA",
                "Pass": "#4ADE80", "Fail": "#FB7185"}
    return {"department": "#0B7A75", "histogram": "#457B9D",
            "Pass": "#16804A", "Fail": "#D65A5A"}


@st.cache_data
def read_csv(data_source):
    return pd.read_csv(data_source)


def tidy_label(value):
    return str(value).replace("_", " ")


def load_dataset():
    st.sidebar.title("Student Performance")
    st.sidebar.caption("Academic results dashboard")
    uploaded = st.sidebar.file_uploader("Upload a CSV", type=["csv"])

    if uploaded is not None:
        data = read_csv(uploaded)
        st.sidebar.success("Using your uploaded CSV")
    elif DATA_FILE.exists():
        data = read_csv(DATA_FILE)
    else:
        st.warning("Upload the cleaned student CSV to open the dashboard.")
        st.stop()

    missing = REQUIRED_COLUMNS - set(data.columns)
    if missing:
        st.error("This CSV is missing required columns: " + ", ".join(sorted(missing)))
        st.stop()

    data = data.copy()
    for column in [
        "Semester",
        "Attendance_Percentage",
        "Study_Hours_Per_Day",
        "Average_Score",
    ]:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    data["Final_Result"] = data["Final_Result"].astype(str).str.strip().str.title()
    data["Department"] = data["Department"].astype(str).str.strip()
    data["Gender"] = data["Gender"].astype(str).str.strip()
    return data


def sidebar_filters(data):
    st.sidebar.divider()
    page = st.sidebar.radio(
        "Go to",
        ["Overview", "Department view", "Score factors", "Student records"],
    )

    departments = sorted(data["Department"].dropna().unique().tolist())
    semesters = sorted(data["Semester"].dropna().unique().tolist())
    genders = sorted(data["Gender"].dropna().unique().tolist())
    results = sorted(data["Final_Result"].dropna().unique().tolist())

    st.sidebar.subheader("Filters")
    picked_departments = st.sidebar.multiselect(
        "Department", departments, default=departments
    )
    picked_semesters = st.sidebar.multiselect("Semester", semesters, default=semesters)
    picked_genders = st.sidebar.multiselect("Gender", genders, default=genders)
    picked_results = st.sidebar.multiselect("Final result", results, default=results)

    filtered = data[
        data["Department"].isin(picked_departments)
        & data["Semester"].isin(picked_semesters)
        & data["Gender"].isin(picked_genders)
        & data["Final_Result"].isin(picked_results)
    ].copy()
    return page, filtered


def show_kpis(data):
    total = len(data)
    pass_rate = (
        (data["Final_Result"].eq("Pass").sum() / total * 100) if total else 0
    )
    avg_score = data["Average_Score"].mean() if total else 0
    avg_attendance = data["Attendance_Percentage"].mean() if total else 0
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Students", f"{total:,}")
    k2.metric("Average score", f"{avg_score:.2f}" if total else "—")
    k3.metric("Pass percentage", f"{pass_rate:.2f}%")
    k4.metric("Average attendance", f"{avg_attendance:.2f}%" if total else "—")


def chart_department(data):
    grouped = (
        data.groupby("Department", as_index=False)
        .agg(Average_Score=("Average_Score", "mean"), Students=("Student_ID", "count"))
        .sort_values("Average_Score", ascending=False)
    )
    chart = px.bar(
        grouped,
        x="Department",
        y="Average_Score",
        hover_data={"Students": True, "Average_Score": ":.2f"},
        color_discrete_sequence=[chart_colors()["department"]],
        title="Average score by department",
    )
    chart.update_layout(yaxis_title="Average score", showlegend=False)
    return style_chart(chart)


def chart_results(data):
    grouped = data["Final_Result"].value_counts().rename_axis("Final result").reset_index(name="Students")
    chart = px.pie(
        grouped,
        names="Final result",
        values="Students",
        hole=0.62,
        color="Final result",
        color_discrete_map={"Pass": chart_colors()["Pass"], "Fail": chart_colors()["Fail"]},
        title="Pass and fail counts",
    )
    chart.update_traces(textposition="outside", textinfo="label+percent")
    return style_chart(chart)


def chart_distribution(data):
    chart = px.histogram(
        data,
        x="Average_Score",
        nbins=12,
        color_discrete_sequence=[chart_colors()["histogram"]],
        title="Distribution of average scores",
    )
    chart.update_layout(xaxis_title="Average score", yaxis_title="Students")
    return style_chart(chart)


def chart_relationship(data, x_field, title, x_title):
    chart = px.scatter(
        data,
        x=x_field,
        y="Average_Score",
        color="Final_Result",
        hover_name="Student_ID",
        hover_data=["Department", "Semester"],
        color_discrete_map={"Pass": chart_colors()["Pass"], "Fail": chart_colors()["Fail"]},
        title=title,
    )
    chart.update_layout(xaxis_title=x_title, yaxis_title="Average score")
    return style_chart(chart)


def show_overview(data):
    show_kpis(data)
    left, right = st.columns(2)
    with left:
        st.plotly_chart(chart_department(data), use_container_width=True)
    with right:
        if data.empty:
            st.info("No rows match these filters.")
        else:
            st.plotly_chart(chart_results(data), use_container_width=True)

    left, right = st.columns(2)
    with left:
        if not data.empty:
            st.plotly_chart(chart_distribution(data), use_container_width=True)
    with right:
        if not data.empty:
            st.plotly_chart(
                chart_relationship(
                    data,
                    "Attendance_Percentage",
                    "Attendance and average score",
                    "Attendance percentage",
                ),
                use_container_width=True,
            )


def show_department(data):
    show_kpis(data)
    st.plotly_chart(chart_department(data), use_container_width=True)
    summary = (
        data.groupby("Department", as_index=False)
        .agg(
            Students=("Student_ID", "count"),
            Average_Score=("Average_Score", "mean"),
            Average_Attendance=("Attendance_Percentage", "mean"),
            Pass_Count=("Final_Result", lambda values: values.eq("Pass").sum()),
        )
        .sort_values("Average_Score", ascending=False)
    )
    summary = summary.rename(columns={column: tidy_label(column) for column in summary.columns})
    st.subheader("Department summary")
    st.dataframe(summary.round(2), use_container_width=True, hide_index=True)


def show_score_factors(data):
    show_kpis(data)
    left, right = st.columns(2)
    with left:
        st.plotly_chart(
            chart_relationship(
                data,
                "Attendance_Percentage",
                "Attendance and average score",
                "Attendance percentage",
            ),
            use_container_width=True,
        )
    with right:
        st.plotly_chart(
            chart_relationship(
                data,
                "Study_Hours_Per_Day",
                "Study hours and average score",
                "Study hours per day",
            ),
            use_container_width=True,
        )
    st.caption("These charts show patterns in the selected records; they do not prove that one measure caused another.")


def show_records(data):
    show_kpis(data)
    display_data = data.rename(columns={column: tidy_label(column) for column in data.columns})
    st.dataframe(display_data, use_container_width=True, hide_index=True)
    st.download_button(
        "Download filtered records",
        data.to_csv(index=False).encode("utf-8"),
        file_name="filtered_student_performance.csv",
        mime="text/csv",
        disabled=data.empty,
    )


def main():
    data = load_dataset()
    page, filtered = sidebar_filters(data)

    st.title("Student Academic Performance Dashboard")
    st.caption("Explore scores, attendance, study hours, and final results.")
    st.caption(f"Showing {len(filtered):,} of {len(data):,} student records")

    if filtered.empty:
        st.warning("No students match the selected filters. Change a filter in the sidebar.")
        return

    if page == "Overview":
        show_overview(filtered)
    elif page == "Department view":
        show_department(filtered)
    elif page == "Score factors":
        show_score_factors(filtered)
    else:
        show_records(filtered)

    with st.expander("About the measures"):
        st.write(
            "Average score, average attendance, and pass percentage are recalculated "
            "for the selected filters. Final_Result is treated as the label already "
            "present in the dataset."
        )


if __name__ == "__main__":
    main()
