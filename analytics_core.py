import pandas as pd
import numpy as np

def get_numeric(df):
    return df.select_dtypes(include=np.number).columns.tolist()

def profile_dataframe(df):
    rows = []
    n = len(df)
    for col in df.columns:
        s = df[col]
        nunique = s.nunique(dropna=True)
        dtype = str(s.dtype)
        if pd.api.types.is_bool_dtype(s):
            inferred = "Binary"
        elif pd.api.types.is_numeric_dtype(s):
            vals = s.dropna().unique()
            if nunique == 2:
                inferred = "Binary / numeric"
            elif nunique <= 10 and all(float(x).is_integer() for x in vals[:min(len(vals), 100)]):
                inferred = "Ordinal or discrete (review)"
            else:
                inferred = "Continuous numeric (review)"
        elif pd.api.types.is_datetime64_any_dtype(s):
            inferred = "Date/time"
        else:
            inferred = "Categorical / text"
        rows.append({
            "Variable": col, "Data type": dtype, "Suggested scale": inferred,
            "Non-missing": int(s.notna().sum()), "Missing": int(s.isna().sum()),
            "Missing (%)": round(s.isna().mean()*100, 2),
            "Unique values": int(nunique), "Example values": ", ".join(map(str, s.dropna().unique()[:4]))
        })
    return pd.DataFrame(rows)

def objective_recommendations(objective, outcome, predictors, grouping, df):
    text = objective.lower()
    recs = []
    if outcome and outcome in df.columns:
        y = df[outcome]
        if pd.api.types.is_numeric_dtype(y):
            if grouping and grouping in df.columns and df[grouping].nunique() == 2:
                recs.append(("Independent samples t-test / Welch t-test",
                    f"Compare the mean of {outcome} across the two groups in {grouping}.",
                    "Numeric outcome and two independent groups. Check group sizes, outliers and within-group distributions; use Welch when variances differ."))
            elif grouping and grouping in df.columns and df[grouping].nunique() > 2:
                recs.append(("One-way ANOVA / Welch ANOVA",
                    f"Compare mean {outcome} across categories of {grouping}.",
                    "Numeric outcome and three or more independent groups. Check residuals and variance homogeneity; use Welch/Games-Howell when appropriate."))
            if predictors:
                recs.append(("Multiple linear regression (OLS)",
                    f"Estimate the association between {outcome} and selected predictors.",
                    "Numeric outcome. Assess linearity, residual behaviour, heteroscedasticity, influential cases and multicollinearity."))
            if any(k in text for k in ["relationship", "association", "correlation", "related"]):
                recs.append(("Pearson or Spearman correlation",
                    f"Assess association between numeric variables including {outcome}.",
                    "Use Pearson for approximately linear relationships and suitable continuous measures; Spearman for monotonic relationships or ordinal/ranked data."))
        else:
            if y.nunique(dropna=True) == 2:
                recs.append(("Binary logistic regression",
                    f"Model the probability of the two-category outcome {outcome}.",
                    "Binary outcome. Check independence, separation, predictor functional form, multicollinearity and adequate outcome events."))
            else:
                recs.append(("Chi-square test of independence",
                    f"Test association between {outcome} and a categorical explanatory variable.",
                    "Both variables categorical. Inspect expected cell counts; consider Fisher's exact test for sparse 2x2 tables."))
    if grouping and grouping in df.columns and not recs:
        recs.append(("Frequency table and chi-square test",
                    f"Describe and test categorical patterns involving {grouping}.",
                    "Suitable when variables are categorical; inspect expected frequencies."))
    if not recs:
        recs.append(("Descriptive statistics and exploratory analysis",
                    "Summarise the dataset before selecting an inferential method.",
                    "A research objective and variable roles are needed for a defensible inferential recommendation."))
    return recs

