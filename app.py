import os
import io
import json
import re
import pandas as pd
import numpy as np
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="InsightAI | Data Analyst", page_icon="📊", layout="wide")

# ---------- Styling ----------
st.markdown("""
<style>
.block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
.metric-card {background: #f4f7fb; padding: 14px 18px; border-radius: 12px;}
.small-muted {color: #667085; font-size: 0.9rem;}
</style>
""", unsafe_allow_html=True)

st.title("📊 InsightAI — AI Data Analyst")
st.caption("Upload a CSV or Excel file, explore your data, create visualisations and ask questions about your dataset.")

with st.sidebar:
    st.header("⚙️ Settings")
    st.write("**AI assistant**")
    try:
        saved_api_key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        saved_api_key = ""
    api_key = st.text_input(
        "Gemini API key (optional)",
        value=saved_api_key,
        type="password",
        help="You can enter a key here, or configure GEMINI_API_KEY in Streamlit Secrets. Analytics work without it."
    )
    st.caption("Your key is used only for requests from this app session. Do not publish it in GitHub.")
    st.divider()
    st.markdown("**How to use**")
    st.markdown("1. Upload a CSV/XLSX file.\n2. Explore the Overview and Charts tabs.\n3. Ask a question in the AI Analyst tab.")

uploaded = st.file_uploader("Choose a dataset", type=["csv", "xlsx", "xls"])

def load_data(file):
    name = file.name.lower()
    if name.endswith(".csv"):
        # Try common encodings and delimiter detection
        raw = file.getvalue()
        for encoding in ("utf-8", "utf-8-sig", "latin-1"):
            try:
                return pd.read_csv(io.BytesIO(raw), encoding=encoding, sep=None, engine="python")
            except Exception:
                continue
        raise ValueError("Could not read this CSV. Check its format or encoding.")
    return pd.read_excel(file)

def safe_numeric(df):
    return df.select_dtypes(include=np.number)

def dataset_summary(df):
    numeric = safe_numeric(df)
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "missing_cells": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "numeric_columns": list(numeric.columns),
        "categorical_columns": list(df.select_dtypes(include=["object", "category", "bool"]).columns),
    }

def make_context(df):
    summary = dataset_summary(df)
    numeric = safe_numeric(df)
    describe = numeric.describe().round(3).to_string() if not numeric.empty else "No numeric columns."
    missing = df.isna().sum().sort_values(ascending=False).head(15).to_string()
    sample = df.head(8).to_string(index=False)
    return f"""
Dataset dimensions: {df.shape[0]} rows x {df.shape[1]} columns
Columns and types:
{df.dtypes.to_string()}
Missing values by column:
{missing}
Numeric summary:
{describe}
First rows:
{sample}
"""

def ask_gemini(question, context, key):
    try:
        from google import genai
        client = genai.Client(api_key=key)
        prompt = f"""You are a careful data analyst. Answer the user's question using only the dataset information below.
If the data provided is insufficient, say so. Do not invent calculations or claim to have run code.
Explain insights in simple language and mention relevant column names.

DATASET CONTEXT:
{context}

USER QUESTION:
{question}
"""
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"AI request failed: {e}. Check your API key and internet connection."

if uploaded is None:
    st.info("👆 Upload a CSV or Excel dataset to get started.")
    st.subheader("What you can do")
    c1, c2, c3 = st.columns(3)
    c1.markdown("### 🔎 Explore\nView dataset shape, data types, missing values and descriptive statistics.")
    c2.markdown("### 📈 Visualise\nCreate interactive charts by selecting columns.")
    c3.markdown("### ✨ Ask AI\nAsk questions in plain English with an optional Gemini API key.")
    st.stop()

try:
    df = load_data(uploaded)
except Exception as e:
    st.error(f"Unable to load file: {e}")
    st.stop()

if df.empty:
    st.warning("The uploaded dataset is empty.")
    st.stop()

# Clean column labels for display only; retain original data names.
st.success(f"Loaded **{uploaded.name}** successfully.")
summary = dataset_summary(df)
tab1, tab2, tab3, tab4 = st.tabs(["📌 Overview", "🧹 Data Quality", "📈 Visualisations", "🤖 AI Analyst"])

with tab1:
    st.subheader("Dataset overview")
    a, b, c, d = st.columns(4)
    a.metric("Rows", f"{summary['rows']:,}")
    b.metric("Columns", f"{summary['columns']:,}")
    c.metric("Missing cells", f"{summary['missing_cells']:,}")
    d.metric("Duplicate rows", f"{summary['duplicate_rows']:,}")
    st.markdown("#### Data preview")
    st.dataframe(df.head(100), use_container_width=True)
    st.markdown("#### Column information")
    info = pd.DataFrame({
        "Column": df.columns.astype(str),
        "Data type": [str(t) for t in df.dtypes],
        "Non-null values": [int(df[col].notna().sum()) for col in df.columns],
        "Missing values": [int(df[col].isna().sum()) for col in df.columns],
        "Unique values": [int(df[col].nunique(dropna=True)) for col in df.columns],
    })
    st.dataframe(info, use_container_width=True, hide_index=True)
    numeric = safe_numeric(df)
    if not numeric.empty:
        st.markdown("#### Descriptive statistics")
        st.dataframe(numeric.describe().T.round(3), use_container_width=True)

with tab2:
    st.subheader("Data quality report")
    missing_df = pd.DataFrame({
        "Column": df.columns.astype(str),
        "Missing values": [int(df[col].isna().sum()) for col in df.columns],
        "Missing %": [(float(df[col].isna().mean()) * 100) for col in df.columns]
    }).sort_values("Missing values", ascending=False)
    st.markdown("#### Missing values")
    st.dataframe(missing_df, use_container_width=True, hide_index=True)
    if summary["missing_cells"] == 0:
        st.success("No missing values found.")
    else:
        st.warning(f"Found {summary['missing_cells']} missing cells.")
    st.markdown("#### Duplicate rows")
    st.write(f"**{summary['duplicate_rows']}** duplicate rows detected.")
    st.markdown("#### Optional cleaning")
    st.caption("Cleaning creates a downloadable copy; your uploaded source file is not changed.")
    clean_option = st.selectbox("Choose a cleaning operation", [
        "No cleaning", "Remove duplicate rows", "Drop rows with any missing values",
        "Fill numeric missing values with column median", "Fill missing values with column mode"
    ])
    cleaned = df.copy()
    if clean_option == "Remove duplicate rows":
        cleaned = cleaned.drop_duplicates()
    elif clean_option == "Drop rows with any missing values":
        cleaned = cleaned.dropna()
    elif clean_option == "Fill numeric missing values with column median":
        for col in cleaned.select_dtypes(include=np.number).columns:
            cleaned[col] = cleaned[col].fillna(cleaned[col].median())
    elif clean_option == "Fill missing values with column mode":
        for col in cleaned.columns:
            modes = cleaned[col].mode(dropna=True)
            if not modes.empty:
                cleaned[col] = cleaned[col].fillna(modes.iloc[0])
    st.write(f"Rows after selected operation: **{len(cleaned):,}**")
    out = io.BytesIO()
    if uploaded.name.lower().endswith(".csv"):
        cleaned.to_csv(out, index=False)
        mime = "text/csv"
        download_name = "cleaned_dataset.csv"
    else:
        cleaned.to_excel(out, index=False)
        mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        download_name = "cleaned_dataset.xlsx"
    st.download_button("⬇️ Download cleaned dataset", out.getvalue(), download_name, mime)

with tab3:
    st.subheader("Build an interactive chart")
    all_cols = list(df.columns)
    numeric_cols = list(safe_numeric(df).columns)
    chart_type = st.selectbox("Chart type", ["Bar chart", "Line chart", "Scatter plot", "Histogram", "Box plot", "Pie chart"])
    if chart_type == "Histogram":
        if not numeric_cols:
            st.warning("No numeric columns are available for a histogram.")
        else:
            x = st.selectbox("Numeric column", numeric_cols)
            fig = px.histogram(df, x=x, title=f"Distribution of {x}", marginal="box")
            st.plotly_chart(fig, use_container_width=True)
    elif chart_type == "Pie chart":
        if not all_cols:
            st.warning("No columns available.")
        else:
            names = st.selectbox("Category column", all_cols)
            counts = df[names].fillna("Missing").astype(str).value_counts().head(20).reset_index()
            counts.columns = [names, "Count"]
            fig = px.pie(counts, names=names, values="Count", title=f"Distribution of {names}")
            st.plotly_chart(fig, use_container_width=True)
    else:
        if chart_type in ("Scatter plot", "Box plot") and not numeric_cols:
            st.warning("At least one numeric column is required.")
        elif chart_type in ("Bar chart", "Line chart") and not all_cols:
            st.warning("No columns available.")
        else:
            x_options = numeric_cols if chart_type in ("Scatter plot", "Box plot") else all_cols
            x = st.selectbox("X-axis / category", x_options)
            y_options = [col for col in numeric_cols if col != x]
            y = st.selectbox("Y-axis (numeric)", y_options) if y_options and chart_type != "Box plot" else None
            color_options = ["None"] + [col for col in all_cols if col not in (x, y)]
            color = st.selectbox("Colour grouping (optional)", color_options)
            color_arg = None if color == "None" else color
            if chart_type == "Bar chart":
                plot_df = df.groupby(x, dropna=False)[y].mean().reset_index() if y else df[x].value_counts().head(30).rename_axis(x).reset_index(name="Count")
                fig = px.bar(plot_df, x=x, y=y if y else "Count", color=color_arg if color_arg in plot_df.columns else None, title=f"{y or 'Count'} by {x}")
            elif chart_type == "Line chart":
                if y is None:
                    st.warning("Choose a dataset with at least one numeric column.")
                    fig = None
                else:
                    plot_df = df.groupby(x, dropna=False)[y].mean().reset_index().sort_values(x)
                    fig = px.line(plot_df, x=x, y=y, markers=True, title=f"{y} by {x}")
            elif chart_type == "Scatter plot":
                fig = px.scatter(df, x=x, y=y, color=color_arg, title=f"{y} vs {x}") if y else None
            else:
                fig = px.box(df, x=x, y=y, color=color_arg, title=f"Distribution of {y} by {x}") if y else px.box(df, y=x, title=f"Distribution of {x}")
            if fig is not None:
                st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.subheader("Ask questions about your data")
    st.write("Examples: *Which column has the most missing values?* • *Summarise the dataset.* • *What patterns do you notice?*")
    question = st.text_area("Your question", placeholder="e.g. Summarise the dataset and highlight three useful insights.")
    if st.button("✨ Analyse with AI", type="primary"):
        if not question.strip():
            st.warning("Enter a question first.")
        elif not api_key.strip():
            st.warning("Add a Gemini API key in the sidebar to enable AI answers. The rest of the dashboard works without it.")
        else:
            with st.spinner("Analysing your dataset..."):
                answer = ask_gemini(question.strip(), make_context(df), api_key.strip())
            st.markdown("### AI analysis")
            st.write(answer)
    st.divider()
    st.markdown("#### Quick insights (no API key required)")
    numeric = safe_numeric(df)
    if not numeric.empty:
        col = st.selectbox("Choose a numeric column for quick insights", list(numeric.columns), key="quick_numeric")
        vals = numeric[col].dropna()
        if not vals.empty:
            x1, x2, x3 = st.columns(3)
            x1.metric("Average", f"{vals.mean():,.3f}")
            x2.metric("Median", f"{vals.median():,.3f}")
            x3.metric("Standard deviation", f"{vals.std():,.3f}" if len(vals) > 1 else "N/A")
            st.write(f"Minimum: **{vals.min():,.3f}** · Maximum: **{vals.max():,.3f}**")
    else:
        st.info("No numeric columns found for quick statistical insights.")

st.divider()
st.caption("InsightAI is an educational analytics tool. Verify important conclusions before making business decisions.")
