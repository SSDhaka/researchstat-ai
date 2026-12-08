# ResearchStat AI
**From Research Data to Research Insights**

A working first release of an academic research analytics platform for MBA, PhD and postgraduate researchers, with particular relevance to agribusiness, management, agricultural economics, marketing and social sciences.

## What works in this release

- `.xlsx` Excel upload and worksheet selection
- Dataset preview and variable profile
- Missing-cell and duplicate-row screening (no automatic changes)
- Preliminary objective-based test recommendations
- Descriptive statistics
- Pearson and Spearman correlation
- Welch independent-samples t-test
- One-way ANOVA
- Chi-square test of independence
- Multiple linear regression (OLS), including a Breusch-Pagan diagnostic
- Binary logistic regression
- Cronbach's alpha
- Editable Word and Excel result exports
- Basic methodology learning centre

## Important scope statement

This is **Release 0.1 (MVP)**. It is not the complete platform described in the 30-page project specification. SEM/CFA, panel econometrics, causal inference, advanced time-series, Bayesian models, operations research, deep learning, authentication, database-backed project history, multi-user workspaces and AI/LLM interpretation are not implemented in this release. They must not be advertised as available until separately implemented and validated.

Recommendations are preliminary, rule-based suggestions. The researcher must confirm the objective, sampling design, variable definitions, measurement scales and method-specific assumptions. Statistical association does not establish causation.

## Run locally

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed in the terminal (usually http://localhost:8501).

## Publish through GitHub

1. Create a new **public** repository on GitHub named `researchstat-ai`.
2. Upload all files and folders from this project (including `.streamlit/config.toml`).
3. Visit https://share.streamlit.io/ and sign in with GitHub.
4. Choose **New app**, select your repository, branch `main`, and main file `app.py`.
5. Deploy. Streamlit will install packages from `requirements.txt`.
6. Your app will receive a public `*.streamlit.app` address.

Every push to the connected branch can trigger a redeployment.

### Git command option

```bash
git init
git add .
git commit -m "Initial ResearchStat AI MVP"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/researchstat-ai.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.

## Suggested repository structure

```text
researchstat-ai/
├── app.py
├── analytics_core.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
└── tests/
    └── test_smoke.py
```

## Data privacy

The public demo is not a secure multi-tenant research-data service. Do not upload personal, confidential, commercially sensitive or identifiable research data. For a production multi-user service, add authentication, authorization, private object storage, encryption, retention controls, audit logs, rate limits, secure background jobs and a privacy notice before inviting users to upload sensitive data.

## Roadmap aligned with the full project brief

- Phase 1: robust Excel ingestion, schema/scale review, cleaning approvals, secure user accounts and project storage
- Phase 2: validated core tests, diagnostics, effect sizes, confidence intervals and method-specific assumption engine
- Phase 3: EFA/CFA/SEM, mediation, moderation and clustering
- Phase 4: panel econometrics, causal inference and forecasting
- Phase 5: operations research, optimization, MCDM and simulation
- Phase 6: machine learning, NLP and explainable AI
- Phase 7: Bayesian and experimental methods
- Phase 8: verified AI interpretation, complete dissertation reports, security and production deployment

Each method should be independently tested against trusted reference calculations before being marked operational.
