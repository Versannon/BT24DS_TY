# Practical 12B: Capstone Project Presentation & Storytelling Guide

## Project Title
**Diabetes Progression Analysis, Prediction & Risk Stratification Dashboard**

## 1. Slide-by-Slide Presentation Structure (8–10 Minutes)
1. **Slide 1 — Title & Problem Statement:**
   - Objective: Identify key clinical drivers of 1-year diabetes progression ($n=442$ patients, 10 baseline features) and build a predictive & exploratory BI dashboard.
2. **Slide 2 — Dataset & Methodology (CRISP-DM):**
   - Data understanding (no missing values, standardized baseline features), train/test split (80/20), statistical correlation testing, regression pipelines, K-Means clustering, and Plotly interactive dashboard.
3. **Slide 3 — Exploratory Data Analysis & Hypothesis Testing:**
   - Strongest positive drivers: **BMI** ($r = 0.586$, $p < 0.0001$) and **Serum Triglycerides `s5`** ($r = 0.566$).
   - Negative driver: **HDL Lipoprotein `s3`** ($r = -0.395$).
   - Reject $H_0$: Pearson correlation between BMI and progression is statistically significant.
4. **Slide 4 — Predictive Modeling Comparison:**
   - Compare Linear Regression, Ridge Regression ($\alpha=1.0$), and Random Forest Regressor on unseen test data ($n=89$).
   - **Best Model by Test RMSE:** Ridge Regression (`MAE = 42.81`, `RMSE = 53.78`, `R² = 0.454`).
   - Permutation importance highlights `s5`, `s1`, and `bmi` as top model drivers.
5. **Slide 5 — Unsupervised Patient Clustering (K-Means + PCA):**
   - K-Means ($k=3$) reveals 3 distinct exploratory patient profiles (Low, Moderate, High progression cohorts), visualized via 2D PCA (`55.2%` variance explained).
6. **Slide 6 — Live Interactive Dashboard Demo (`Diabetes_Capstone_Dashboard.html`):**
   - Walk through BMI vs Progression scatter, Cluster progression boxplots, Risk Tier averages (`78.8` vs `146.9` vs `230.1`), and correlation drivers.
7. **Slide 7 — Recommendations, Limitations & Ethics:**
   - Clinical focus on BMI & triglyceride (`s5`) monitoring.
   - Limitations: Small cohort ($n=442$), observational correlations do not prove causation, requires external validation before clinical deployment.

## 2. Anticipated Viva Questions & Crisp Answers
- **Why put `SimpleImputer` and `StandardScaler` inside a `Pipeline`?** To prevent data leakage by fitting imputation/scaling statistics strictly on `X_train` and applying them to `X_test`.
- **Why did Ridge Regression slightly beat Linear Regression and Random Forest here?** With $n=442$ and correlated serum features (`s1`–`s6`), L2 regularization reduces coefficient variance and avoids overfitting.
- **What is the difference between correlation and causation?** Correlation measures linear association ($r = 0.586$); proving causation requires controlled clinical trials or causal inference methods.
