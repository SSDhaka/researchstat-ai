import io
import json
import math
from datetime import datetime

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.stats as stats
import streamlit as st
import statsmodels.api as sm
import statsmodels.formula.api as smf
from analytics_core import get_numeric, profile_dataframe, objective_recommendations
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.outliers_influence import variance_inflation_factor

st.set_page_config(page_title="ResearchStat AI", page_icon="📊", layout="wide")

st.markdown("""
<style>
.main {background: #f7f9fc;}
[data-testid="stSidebar"] {background: #10243a;}
[data-testid="stSidebar"] * {color: #f4f7fb !important;}
.hero {padding: 1.5rem 1.8rem; border-radius: 16px; color: white;
background: linear-gradient(115deg,#10243a,#176b70);}
.hero h1 {font-size: 2.25rem; margin-bottom: .25rem;}
.hero p {opacity:.9; margin-bottom:0;}
.small-note {font-size:.86rem;color:#607080;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>ResearchStat AI</h1>
<p>From Research Data to Research Insights · Statistical Research Analytics Platform</p>
</div>
""", unsafe_allow_html=True)

st.caption("An academic analytics workspace for MBA, PhD and postgraduate researchers | Initial working release")

if "df" not in st.session_state:
    st.session_state.df = None
if "sheet_name" not in st.session_state:
    st.session_state.sheet_name = None
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None
if "analysis_title" not in st.session_state:
    st.session_state.analysis_title = None

with st.sidebar:
    st.markdown("## ResearchStat AI")
    page = st.radio("Workspace", [
        "Dashboard", "Upload & Data Explorer", "Objective-Based Test Advisor",
        "Statistical Analysis Lab", "Reports & Learning"
    ])
    st.divider()
    st.markdown("**Release 0.1 · MVP**")
    st.caption("Only methods marked operational in this release are executable. More modules will be added in later releases.")
    st.caption("Privacy: this deployment processes uploaded workbooks in the app session. Do not upload identifiable or confidential data to a public demo.")

def fig_to_bytes(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()

def make_excel_report(result_df, profile_df=None):
    out = io.BytesIO()
    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        result_df.to_excel(writer, sheet_name="Analysis", index=False)
        if profile_df is not None:
            profile_df.to_excel(writer, sheet_name="Data profile", index=False)
    out.seek(0)
    return out.getvalue()

def make_docx_report(title, narrative, result_df):
    from docx import Document
    from docx.shared import Inches, Pt
    doc = Document()
    doc.add_heading("ResearchStat AI – Analysis Report", 0)
    doc.add_paragraph(f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M')}")
    doc.add_heading(title, level=1)
    for para in narrative.split("\n\n"):
        if para.strip():
            doc.add_paragraph(para.strip())
    doc.add_heading("Results", level=2)
    table = doc.add_table(rows=1, cols=len(result_df.columns))
    table.style = "Light Shading Accent 1"
    for i, col in enumerate(result_df.columns):
        table.rows[0].cells[i].text = str(col)
    for _, row in result_df.iterrows():
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
    doc.add_paragraph("Methodological note: Interpret findings in light of the study design, measurement, sampling and diagnostic evidence. Statistical association does not by itself establish causation.")
    b = io.BytesIO()
    doc.save(b)
    b.seek(0)
    return b.getvalue()

def show_data_status(df):
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Observations", f"{len(df):,}")
    c2.metric("Variables", f"{df.shape[1]:,}")
    c3.metric("Missing cells", f"{int(df.isna().sum().sum()):,}")
    c4.metric("Duplicate rows", f"{int(df.duplicated().sum()):,}")

if page == "Dashboard":
    st.subheader("Research analytics workspace")
    st.write("Move from an Excel workbook to transparent statistical analysis, objective-led method recommendations and editable research outputs.")
    if st.session_state.df is None:
        st.info("Start by uploading an Excel workbook (.xlsx) from **Upload & Data Explorer**.")
    else:
        show_data_status(st.session_state.df)
        st.success(f"Active worksheet: {st.session_state.sheet_name}")
        st.dataframe(st.session_state.df.head(8), use_container_width=True)
    st.markdown("### What is operational in this release?")
    cols = st.columns(3)
    for col, title, desc in zip(cols,
        ["Excel data profiling","Objective-based recommendations","Core statistical analysis"],
        ["Workbook sheets, data types, missing values, duplicates and previews.",
         "Recommendations based on the research objective and selected variable roles.",
         "Descriptive statistics, correlations, t-tests, ANOVA, chi-square, OLS, logistic regression and Cronbach's alpha."]):
        with col:
            st.markdown(f"**{title}**")
            st.write(desc)
    st.warning("This is the first working release, not the complete 30-page specification. Advanced SEM, panel econometrics, causal inference, Bayesian analysis, optimization and deep learning are planned modules, not yet operational.")

elif page == "Upload & Data Explorer":
    st.subheader("1. Upload and explore your Excel dataset")
    uploaded = st.file_uploader("Upload an Excel workbook (.xlsx only)", type=["xlsx"], accept_multiple_files=False)
    if uploaded:
        try:
            workbook = pd.ExcelFile(uploaded, engine="openpyxl")
            sheet = st.selectbox("Select worksheet", workbook.sheet_names)
            df = pd.read_excel(workbook, sheet_name=sheet)
            st.session_state.df = df
            st.session_state.sheet_name = sheet
            st.session_state.analysis_result = None
            st.success("Workbook loaded. Original values have not been modified.")
        except Exception as e:
            st.error(f"Could not read this workbook: {e}")
    if st.session_state.df is not None:
        df = st.session_state.df
        show_data_status(df)
        st.markdown("### Data preview")
        st.dataframe(df.head(100), use_container_width=True)
        st.markdown("### Variable profile")
        prof = profile_dataframe(df)
        st.dataframe(prof, use_container_width=True)
        st.markdown("### Data-quality screening")
        missing = df.isna().sum()
        duplicates = int(df.duplicated().sum())
        if missing.sum() == 0: st.success("No missing cells detected.")
        else: st.warning(f"{int(missing.sum())} missing cells detected. No imputation has been performed.")
        if duplicates: st.warning(f"{duplicates} duplicate rows detected. They have not been removed.")
        else: st.success("No exact duplicate rows detected.")
        if df.columns.duplicated().any():
            st.error("Duplicate column names exist. Rename them in your source workbook before analysis.")
        st.caption("Automatic scale labels are suggestions only. Confirm nominal, ordinal, interval and ratio meaning using your questionnaire and research design.")
        st.download_button("Download data profile (Excel)", make_excel_report(prof), "researchstat_data_profile.xlsx")
        with st.expander("Review suggested measurement scale for each variable"):
            for _, row in prof.iterrows():
                st.write(f"**{row['Variable']}** — {row['Suggested scale']}")

elif page == "Objective-Based Test Advisor":
    st.subheader("2. Research objective and statistical method advisor")
    df = st.session_state.df
    if df is None:
        st.info("Upload an .xlsx workbook first.")
    else:
        st.write("Describe the research objective and identify variable roles. Recommendations use both your objective and the observed dataset.")
        objective = st.text_area("Research objective / hypothesis", placeholder="Example: To examine the influence of access to credit, training and market information on the business performance of women-led agribusiness enterprises.")
        all_cols = df.columns.tolist()
        outcome = st.selectbox("Outcome / dependent variable", ["— Not selected —"] + all_cols)
        predictors = st.multiselect("Explanatory / independent variables", all_cols)
        grouping = st.selectbox("Grouping / treatment variable (if applicable)", ["— Not selected —"] + all_cols)
        if st.button("Recommend suitable statistical methods", type="primary"):
            y = None if outcome == "— Not selected —" else outcome
            g = None if grouping == "— Not selected —" else grouping
            recs = objective_recommendations(objective, y, predictors, g, df)
            st.session_state.recommendations = recs
        for i, (method, question, reason) in enumerate(st.session_state.get("recommendations", [])):
            st.markdown(f"**{i+1}. {method}**")
            st.write(f"Research question: {question}")
            st.write(f"Suitability and checks: {reason}")
        if st.session_state.get("recommendations"):
            st.info("These are preliminary rule-based recommendations, not an automatic methodological approval. Confirm the sampling design, independence, operational definitions, timing and causal identification before choosing a test.")

elif page == "Statistical Analysis Lab":
    st.subheader("3. Statistical analysis lab")
    df = st.session_state.df
    if df is None:
        st.info("Upload an .xlsx workbook first.")
    else:
        numeric = get_numeric(df)
        categorical = [c for c in df.columns if c not in numeric]
        method = st.selectbox("Choose an operational method", [
            "Descriptive statistics", "Pearson / Spearman correlation",
            "Independent samples t-test (Welch)", "One-way ANOVA",
            "Chi-square test of independence", "Multiple linear regression (OLS)",
            "Binary logistic regression", "Cronbach's alpha (scale reliability)"
        ])
        result = None
        narrative = ""
        title = method
        if method == "Descriptive statistics":
            chosen = st.multiselect("Numeric variables", numeric, default=numeric[:min(8,len(numeric))])
            if st.button("Run descriptive statistics"):
                if not chosen: st.error("Select at least one numeric variable.")
                else:
                    result = df[chosen].describe().T.reset_index().rename(columns={"index":"Variable"})
                    result["Missing"] = df[chosen].isna().sum().values
                    narrative = f"Descriptive statistics were calculated for {len(chosen)} numeric variables using available observations for each variable. The number of valid observations is reported in the count column. Review measurement units, coding and sampling design before drawing substantive conclusions."
        elif method == "Pearson / Spearman correlation":
            x = st.selectbox("Variable 1", numeric, key="corrx")
            y = st.selectbox("Variable 2", [c for c in numeric if c != x], key="corry") if len(numeric)>1 else None
            kind = st.radio("Correlation type", ["Pearson","Spearman"], horizontal=True)
            if st.button("Calculate correlation"):
                if y is None: st.error("At least two numeric variables are required.")
                else:
                    pair = df[[x,y]].dropna()
                    r = stats.pearsonr(pair[x],pair[y]) if kind=="Pearson" else stats.spearmanr(pair[x],pair[y])
                    result = pd.DataFrame([{"Method":kind,"Variable 1":x,"Variable 2":y,"N":len(pair),"Coefficient":r.statistic,"p-value":r.pvalue}])
                    narrative = f"{kind} correlation was calculated using {len(pair)} complete paired observations. The coefficient describes the direction and strength of association. Correlation does not establish causation. Inspect a scatterplot and consider outliers, non-linearity and the measurement scale."
                    fig, ax = plt.subplots()
                    ax.scatter(pair[x],pair[y],alpha=.65)
                    ax.set_xlabel(x); ax.set_ylabel(y); ax.set_title(f"{kind} relationship")
                    st.pyplot(fig)
        elif method == "Independent samples t-test (Welch)":
            y = st.selectbox("Numeric outcome", numeric)
            g = st.selectbox("Two-category grouping variable", [c for c in df.columns if df[c].nunique(dropna=True)==2])
            if st.button("Run Welch t-test"):
                dat = df[[y,g]].dropna()
                groups = [v for v in dat[g].unique()]
                a,b = [dat.loc[dat[g]==v,y].astype(float) for v in groups]
                if min(len(a),len(b)) < 2: st.error("Each group needs at least two valid observations.")
                else:
                    test = stats.ttest_ind(a,b,equal_var=False)
                    lev = stats.levene(a,b)
                    result = pd.DataFrame([{"Outcome":y,"Grouping":g,"Group 1":str(groups[0]),"N1":len(a),"Mean 1":a.mean(),"SD 1":a.std(),"Group 2":str(groups[1]),"N2":len(b),"Mean 2":b.mean(),"SD 2":b.std(),"Welch t":test.statistic,"p-value":test.pvalue,"Levene p":lev.pvalue}])
                    narrative = f"A Welch independent-samples t-test compared {y} between {groups[0]} (n={len(a)}) and {groups[1]} (n={len(b)}). The test does not assume equal population variances. The Levene test is shown as a diagnostic; Welch's test is already robust to unequal variances. Independence must be justified by the sampling design."
        elif method == "One-way ANOVA":
            y = st.selectbox("Numeric outcome", numeric)
            g = st.selectbox("Grouping variable", [c for c in df.columns if 2 <= df[c].nunique(dropna=True) <= 20])
            if st.button("Run one-way ANOVA"):
                dat=df[[y,g]].dropna()
                groups=[v[y].astype(float).values for _,v in dat.groupby(g)]
                if len(groups)<2 or any(len(z)<2 for z in groups): st.error("At least two groups with two or more observations are required.")
                else:
                    test=stats.f_oneway(*groups); lev=stats.levene(*groups)
                    result=pd.DataFrame([{"Outcome":y,"Grouping":g,"Groups":len(groups),"N":len(dat),"F statistic":test.statistic,"p-value":test.pvalue,"Levene p":lev.pvalue}])
                    narrative=f"A one-way ANOVA tested whether the mean of {y} differs across {len(groups)} groups of {g}. A significant omnibus result indicates that at least one group mean differs; it does not identify which groups. Conduct an appropriate post-hoc procedure, such as Tukey or Games-Howell depending on variance assumptions. Independence and residual diagnostics remain the researcher's responsibility."
        elif method == "Chi-square test of independence":
            x=st.selectbox("Categorical variable 1", df.columns.tolist(), key="chix")
            y=st.selectbox("Categorical variable 2", [c for c in df.columns if c!=x], key="chiy")
            if st.button("Run chi-square test"):
                tab=pd.crosstab(df[x],df[y])
                if tab.shape[0]<2 or tab.shape[1]<2: st.error("Both variables must have at least two observed categories.")
                else:
                    chi,p,dof,expected=stats.chi2_contingency(tab)
                    result=pd.DataFrame([{"Variable 1":x,"Variable 2":y,"N":int(tab.values.sum()),"Chi-square":chi,"df":dof,"p-value":p,"Minimum expected count":expected.min(),"Cells expected <5":int((expected<5).sum())}])
                    narrative="A Pearson chi-square test examined whether the two categorical variables are statistically independent. Review expected cell frequencies; when expected counts are sparse, consider an exact test or a substantively justified category strategy. The result indicates association, not causation."
                    st.write("Contingency table")
                    st.dataframe(tab)
        elif method == "Multiple linear regression (OLS)":
            y=st.selectbox("Numeric dependent variable", numeric, key="olsy")
            xs=st.multiselect("Predictors", [c for c in df.columns if c!=y], key="olsx")
            if st.button("Estimate OLS regression"):
                if not xs: st.error("Select at least one predictor.")
                else:
                    dat=df[[y]+xs].dropna()
                    if len(dat) <= len(xs)+2: st.error("Insufficient complete observations for this model.")
                    else:
                        try:
                            X=pd.get_dummies(dat[xs],drop_first=True,dtype=float)
                            X=sm.add_constant(X.astype(float))
                            fit=sm.OLS(dat[y].astype(float),X).fit()
                            ci=fit.conf_int()
                            result=pd.DataFrame({"Term":fit.params.index,"Coefficient":fit.params.values,"Std. error":fit.bse.values,"p-value":fit.pvalues.values,"CI lower":ci[0].values,"CI upper":ci[1].values})
                            bp=het_breuschpagan(fit.resid,fit.model.exog)
                            narrative=f"An OLS regression was estimated using {len(dat)} complete observations. R-squared = {fit.rsquared:.3f}; adjusted R-squared = {fit.rsquared_adj:.3f}; model F-test p-value = {fit.f_pvalue:.4g}. The Breusch-Pagan test p-value is {bp[1]:.4g}. Examine residual plots, linearity, influential observations, multicollinearity and model specification. Coefficients describe conditional associations; causal interpretation requires a defensible research design."
                            st.write(f"R² = {fit.rsquared:.3f} | Adjusted R² = {fit.rsquared_adj:.3f} | F-test p = {fit.f_pvalue:.4g}")
                            fig,ax=plt.subplots()
                            ax.scatter(fit.fittedvalues,fit.resid,alpha=.6)
                            ax.axhline(0,linestyle="--")
                            ax.set_xlabel("Fitted values"); ax.set_ylabel("Residuals"); ax.set_title("OLS residuals vs fitted")
                            st.pyplot(fig)
                        except Exception as e: st.error(f"Model could not be estimated: {e}")
        elif method == "Binary logistic regression":
            y=st.selectbox("Binary outcome", [c for c in df.columns if df[c].nunique(dropna=True)==2])
            xs=st.multiselect("Predictors", [c for c in df.columns if c!=y])
            if st.button("Estimate logistic regression"):
                if not xs: st.error("Select at least one predictor.")
                else:
                    dat=df[[y]+xs].dropna().copy()
                    if dat[y].nunique()!=2: st.error("Outcome must contain exactly two categories.")
                    else:
                        try:
                            yy=pd.Categorical(dat[y]).codes
                            X=pd.get_dummies(dat[xs],drop_first=True,dtype=float)
                            X=sm.add_constant(X.astype(float))
                            fit=sm.Logit(yy,X).fit(disp=False)
                            ci=fit.conf_int()
                            result=pd.DataFrame({"Term":fit.params.index,"Log-odds coefficient":fit.params.values,"Odds ratio":np.exp(fit.params.values),"p-value":fit.pvalues.values,"OR CI lower":np.exp(ci[0].values),"OR CI upper":np.exp(ci[1].values)})
                            narrative=f"A binary logistic regression was estimated using {len(dat)} complete observations. The dependent variable was coded from its two observed categories. The model log-likelihood was {fit.llf:.3f}; pseudo R-squared = {fit.prsquared:.3f}. Interpret odds ratios relative to the reference categories. Check separation, event counts, functional form and model stability. This model estimates associations, not causal effects."
                        except Exception as e: st.error(f"Logistic model could not be estimated. Check sparse categories, separation and sample size. Details: {e}")
        elif method == "Cronbach's alpha (scale reliability)":
            items=st.multiselect("Select numeric items belonging to one construct", numeric)
            if st.button("Calculate Cronbach's alpha"):
                if len(items)<2: st.error("Select at least two items.")
                else:
                    dat=df[items].dropna()
                    k=len(items)
                    if len(dat)<2: st.error("Insufficient complete cases.")
                    else:
                        variances=dat.var(axis=0,ddof=1)
                        total_var=dat.sum(axis=1).var(ddof=1)
                        alpha=(k/(k-1))*(1-variances.sum()/total_var) if total_var>0 else np.nan
                        result=pd.DataFrame([{"Items":k,"Complete cases":len(dat),"Cronbach alpha":alpha}])
                        narrative=f"Cronbach's alpha was calculated for {k} items using {len(dat)} complete cases. Alpha is an internal-consistency estimate and does not establish unidimensionality or validity. Reverse-code negatively worded items before calculation and assess dimensionality using an appropriate factor-analysis procedure."
        if result is not None:
            st.markdown("### Computed results")
            st.dataframe(result, use_container_width=True)
            st.session_state.analysis_result=result
            st.session_state.analysis_title=title
            st.session_state.analysis_narrative=narrative
            st.markdown("### Interpretation")
            st.write(narrative)
            st.download_button("Download results (Excel)", make_excel_report(result), "researchstat_analysis.xlsx")
            st.download_button("Download editable Word report", make_docx_report(title,narrative,result), "researchstat_report.docx")

elif page == "Reports & Learning":
    st.subheader("4. Reports and methodology learning centre")
    st.markdown("### Research workflow")
    st.write("1. Define the research objective and hypotheses. 2. Identify outcome, explanatory, grouping and control variables. 3. Confirm measurement scales and sampling design. 4. Inspect missingness, outliers and coding. 5. Select a method justified by the research question. 6. Review method-specific assumptions. 7. Report estimates, uncertainty, effect sizes and limitations.")
    st.markdown("### Quick method guide")
    guide = pd.DataFrame([
        ["Descriptive statistics","Summarise sample characteristics and numeric distributions","Numeric/categorical variables","Counts, percentages, mean, SD, median, IQR"],
        ["Pearson correlation","Linear association between numeric variables","Two numeric variables","Linearity, influential outliers"],
        ["Spearman correlation","Monotonic association or ranked/ordinal data","Ordinal or numeric variables","Monotonicity; independent pairs"],
        ["Welch t-test","Compare two independent group means","Numeric outcome + two groups","Independent observations; group distributions/outliers"],
        ["One-way ANOVA","Compare means across 3+ independent groups","Numeric outcome + categorical group","Independence, residuals, variance; post-hoc if needed"],
        ["Chi-square","Association between categorical variables","Two categorical variables","Expected cell frequencies and independent observations"],
        ["OLS regression","Model numeric outcome conditional on predictors","Numeric outcome","Linearity, residual diagnostics, multicollinearity, specification"],
        ["Logistic regression","Model binary outcome probability","Binary outcome","Separation, events, functional form, multicollinearity"],
        ["Cronbach alpha","Internal consistency of a multi-item scale","2+ scale items","Correct item coding; dimensionality assessed separately"]
    ], columns=["Method","Purpose","Data requirement","Key considerations"])
    st.dataframe(guide, use_container_width=True)
    st.markdown("### Reporting principles")
    st.write("- Report the exact analysis sample size and missing-data handling.")
    st.write("- Include effect sizes and confidence intervals where suitable, not p-values alone.")
    st.write("- A non-significant result is not proof that no effect exists.")
    st.write("- Association, prediction and causal inference are different claims.")
    st.write("- Do not delete, impute, transform or winsorize data without a documented decision.")
    st.caption("This learning centre is a concise starter guide. Detailed tutorials, APA 7 templates and university-specific formats are planned enhancements.")
