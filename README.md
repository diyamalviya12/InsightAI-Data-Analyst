# InsightAI — AI Data Analyst

A beginner-friendly data analytics web app built with Python, Streamlit, Pandas and Plotly. Upload CSV/Excel files, inspect data quality, visualise columns, clean data and optionally ask Gemini questions in natural language.

## Features
- CSV and Excel upload
- Dataset preview, dimensions, data types and unique values
- Missing-value and duplicate-row report
- Descriptive statistics for numeric columns
- Interactive bar, line, scatter, histogram, box and pie charts
- Optional cleaning operations and download of the cleaned file
- Optional Gemini-powered question answering using dataset context
- Quick statistical insights work without an API key

## Run locally

### 1. Install Python
Use Python 3.10 or newer.

### 2. Extract this project and open the folder in VS Code

### 3. Create and activate a virtual environment

Windows PowerShell:
```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
```

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\\Scripts\\Activate.ps1
```

### 4. Install dependencies
```bash
python -m pip install -r requirements.txt
```

### 5. Start the app
```bash
python -m streamlit run app.py
```
The browser should open at `http://localhost:8501`.

## Enable the AI assistant
1. Get a Gemini API key from Google AI Studio: https://aistudio.google.com/app/apikey
2. Run the app.
3. Paste the key into the **Gemini API key** field in the sidebar.
4. Ask a question in the AI Analyst tab.

The dashboard's non-AI analytics work without a key. Never hard-code your API key in `app.py` or commit it to GitHub.

## Deploy to Streamlit Community Cloud
1. Create a GitHub repository, for example `insightai-data-analyst`.
2. Upload `app.py`, `requirements.txt`, `README.md`, `.gitignore`, and `.streamlit/config.toml`.
3. Visit https://share.streamlit.io/ and sign in with GitHub.
4. Choose **Create app**, select your repository, branch and `app.py`.
5. Deploy. Streamlit will install packages from `requirements.txt`.
6. To enable Gemini on the deployed app, use Streamlit app settings → **Secrets** and add:
   ```toml
   GEMINI_API_KEY = "your-key-here"
   ```
   Then update the app to read the secret if you want to use deployment secrets instead of entering the key in the sidebar.

## Important note about API keys
This starter app accepts a key in the sidebar for the current session. For a public portfolio deployment, the safer approach is to store the key in Streamlit Secrets and modify the app to read `st.secrets["GEMINI_API_KEY"]`. Do not expose your key in screenshots, source code, or a public repository.

## Suggested GitHub repository description
An interactive AI-powered data analytics dashboard built using Python, Streamlit, Pandas, Plotly and Gemini API. Supports CSV/Excel uploads, data quality checks, visualisations, data cleaning and natural-language dataset analysis.

## Suggested resume bullet
Built InsightAI, an interactive data analytics application using Python, Pandas and Streamlit that analyses CSV/Excel datasets, detects missing and duplicate data, generates interactive visualisations, supports data cleaning and integrates Gemini for natural-language insights.
