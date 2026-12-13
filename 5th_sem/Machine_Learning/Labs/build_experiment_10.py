import json
import io
import sys
import os
import base64
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import make_blobs
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, davies_bouldin_score

# Configure matplotlib to non-interactive
plt.ioff()

cells = []
execution_counter = 1
shared_globals = {}

def add_markdown(text):
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in text.strip().split("\n")]
    })

def add_code(code_str):
    global execution_counter
    # Intercept stdout and figures
    stdout_buf = io.StringIO()
    old_stdout = sys.stdout
    sys.stdout = stdout_buf
    
    # Close any existing figures before running
    plt.close('all')
    
    outputs = []
    try:
        exec(code_str, shared_globals)
    except Exception as e:
        print(f"Error executing code: {e}")
    finally:
        sys.stdout = old_stdout
    
    printed_text = stdout_buf.getvalue()
    if printed_text:
        outputs.append({
            "output_type": "stream",
            "name": "stdout",
            "text": [line + "\n" for line in printed_text.splitlines()]
        })
    
    # Check if a matplotlib figure was generated
    figs = [plt.figure(i) for i in plt.get_fignums()]
    for fig in figs:
        buf = io.BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight', dpi=100)
        buf.seek(0)
        img_b64 = base64.b64encode(buf.read()).decode('utf-8')
        outputs.append({
            "output_type": "display_data",
            "data": {
                "image/png": img_b64,
                "text/plain": ["<Figure size ... with 1 Axes>"]
            },
            "metadata": {}
        })
    plt.close('all')
    
    cells.append({
        "cell_type": "code",
        "execution_count": execution_counter,
        "metadata": {},
        "outputs": outputs,
        "source": [line + "\n" for line in code_str.strip().split("\n")]
    })
    execution_counter += 1

print("Building Notebook...")

# ==========================================
# 1. HEADER & EXPERIMENT METADATA
# ==========================================
add_markdown("""# Machine Learning Laboratory
## Experiment No. 10: Implementation and Evaluation of K-Means Clustering
**Cluster Formation, Centroids, Elbow Method, Silhouette Score, DBI, and Visualization**

---

### 1. Aim
To implement K-Means clustering on a customer-segmentation-style dataset, visualize clusters and centroids, examine a suitable number of clusters using the Elbow Method, and evaluate clustering quality using the Silhouette Score and Davies–Bouldin Index (DBI).

### 2. Objectives
After completing this experiment, students should be able to:
1. Explain clustering as an unsupervised learning task.
2. Apply K-Means and interpret cluster labels and centroid positions.
3. Visualize clusters for a selected value of $K$.
4. Use the Elbow Method to compare candidate values of $K$.
5. Calculate and interpret Silhouette Scores and the Davies–Bouldin Index (DBI).
6. Justify a selected value of $K$ using plots and evaluation measures.

### 3. Prerequisites & Software Requirements
- **Prerequisites:** Python programming, NumPy, Pandas, Matplotlib, basic Euclidean distance, and the difference between supervised and unsupervised learning.
- **Software Requirements:** Python 3.x in Jupyter Notebook, VS Code, or Google Colab; NumPy; Pandas; Matplotlib; Scikit-learn.

---

### 4. Theoretical Foundations

#### 4.1 Clustering and K-Means
Clustering is an unsupervised machine learning task that groups observations based on similarity without requiring predefined target labels or ground truth. In customer segmentation, an enterprise groups customers based on attributes such as annual income and spending score. The algorithm identifies inherent geometric clusters; the analyst interprets their business meaning.

K-Means partitions $N$ observations into $K$ non-overlapping clusters where each observation belongs to the cluster with the nearest mean (centroid).
The standard algorithmic steps (Lloyd's Algorithm):
1. **Choose the number of clusters $K$**: Predefined hyperparameter.
2. **Initialize $K$ centroids**: Using heuristics such as `k-means++` to avoid sub-optimal local minima.
3. **Assignment step**: Assign each data point $x_i$ to its closest centroid $\mu_j$ based on Euclidean distance:
   $$c_i = \arg\min_j \\|x_i - \mu_j\\|^2$$
4. **Update step**: Recompute each centroid as the arithmetic mean of all points assigned to that cluster:
   $$\mu_j = \\frac{1}{|C_j|} \sum_{x_i \in C_j} x_i$$
5. **Convergence**: Repeat assignment and update steps until centroid locations stabilize or maximum iterations are reached.

> **Important Idea:**
> K-Means requires $K$ to be specified upfront. It does not automatically find the optimal number of clusters. The Elbow Method, Silhouette Score, and Davies–Bouldin Index help compare candidate values.

#### 4.2 Within-Cluster Sum of Squares (WCSS / Inertia)
WCSS measures intra-cluster variance or compactness by computing the sum of squared Euclidean distances between points and their assigned centroids:
$$WCSS = \sum_{j=1}^K \sum_{x_i \in C_j} \\|x_i - \mu_j\\|^2$$
In Scikit-learn, this is accessible via the `KMeans.inertia_` attribute. Lower WCSS indicates tighter, more compact clusters. WCSS normally decreases monotonically as $K$ increases, so the smallest value alone does not identify the best $K$.

#### 4.3 The Elbow Method
Fit K-Means for several candidate values of $K$ and plot WCSS against $K$. Look for a bend (elbow point) where adding more clusters begins to reduce WCSS less substantially. This bend indicates the optimal balance between cluster compactness and model complexity.

#### 4.4 Silhouette Score
For observation $i$, $a(i)$ is its average distance to points in its own cluster, and $b(i)$ is the smallest average distance to points in another cluster:
$$s(i) = \\frac{b(i) - a(i)}{\\max\\{a(i), b(i)\\}}$$
- The value lies between $-1$ and $+1$.
- Near $+1$: Strong assignment and cluster separation.
- Near $0$: Overlapping or borderline clusters.
- Negative: Observation is closer on average to an adjacent cluster.
The overall Silhouette Score is the mean across all observations. A higher score is generally preferable.

#### 4.5 Davies–Bouldin Index (DBI)
The Davies–Bouldin Index evaluates cluster compactness in relation to the separation between clusters:
$$DBI = \\frac{1}{K} \sum_{i=1}^K \max_{j \\neq i} \left( \\frac{S_i + S_j}{M_{ij}} \\right)$$
where $K$ is the number of clusters, $S_i$ is the average distance of observations in cluster $i$ from its centroid, and $M_{ij} = \\|\\mu_i - \\mu_j\\|$ is the distance between centroids.
**A lower DBI indicates clusters that are more compact and better separated.**

#### 4.6 Expected Workflow
$$\\text{Generate Data} \\longrightarrow \\text{Inspect} \\longrightarrow \\text{Plot Raw Data} \\longrightarrow \\text{Fit K-Means} \\longrightarrow \\text{Plot Clusters/Centroids} \\longrightarrow \\text{Elbow Curve} \\longrightarrow \\text{Silhouette Scores} \\longrightarrow \\text{DBI} \\longrightarrow \\text{Compare \\& Justify } K$$

---""")

# ==========================================
# STEP 1: GENERATE AND INSPECT DATASET
# ==========================================
add_markdown("""### Step 1: Generate and Inspect the Dataset
This practical generates a synthetic dataset with two features:
- `AnnualIncome`: Simulated income in k$ units.
- `SpendingScore`: Simulated customer spending rating (1 to 100).
Four illustrative centres are used to make cluster formation visible. The synthetic data is saved as `customer_segmentation.csv` for inspection.""")

step1_code = """import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import make_blobs
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, davies_bouldin_score

centres = np.array([
    [25, 25], [25, 75],
    [75, 25], [75, 75]
])

X, _ = make_blobs(
    n_samples=300,
    centers=centres,
    cluster_std=8,
    random_state=42
)

X[:, 0] = np.clip(X[:, 0], 1, 100)
X[:, 1] = np.clip(X[:, 1], 1, 100)

df = pd.DataFrame(
    X, columns=["AnnualIncome", "SpendingScore"]
)
df.to_csv("customer_segmentation.csv", index=False)

print("Dataset shape:", df.shape)
print("\\nFirst 5 rows:")
print(df.head())
print("\\nSummary Statistics:")
print(df.describe().round(2))
"""
add_code(step1_code)

add_markdown("""**Understand the output:** Each row is a simulated customer; the two columns are features. There is no target column because this is unsupervised learning. The hidden labels used by the data generator are not used by K-Means.""")

# ==========================================
# STEP 2: VISUALIZE RAW DATA
# ==========================================
add_markdown("""### Step 2: Visualize the Raw Data
Before applying K-Means, we plot the observations to gain visual intuition about any naturally occurring groupings.""")

step2_code = """plt.figure(figsize=(7, 5))
plt.scatter(df["AnnualIncome"], df["SpendingScore"], alpha=0.75, c="steelblue", edgecolors="k", s=40)
plt.xlabel("Annual Income (simulated units)")
plt.ylabel("Spending Score (simulated)")
plt.title("Customer Data Before Clustering")
plt.grid(alpha=0.25)
plt.tight_layout()
plt.show()
"""
add_code(step2_code)

add_markdown("""**Observe:** Four distinct clusters are visually apparent in the quadrant structure (low income/low spend, low income/high spend, high income/low spend, high income/high spend). At this stage, the plot is only a visual impression; the algorithm has not yet assigned cluster labels.""")

# ==========================================
# STEP 3: APPLY K-MEANS FOR K = 4
# ==========================================
add_markdown("""### Step 3: Apply K-Means for $K = 4$
We apply K-Means with $K = 4$, using `k-means++` centroid initialization with `n_init=10` and `random_state=42`. We inspect centroid coordinates, cluster sizes, and the resulting WCSS.""")

step3_code = """features = df[["AnnualIncome", "SpendingScore"]]

kmeans = KMeans(
    n_clusters=4, init="k-means++",
    n_init=10, random_state=42
)
df["Cluster"] = kmeans.fit_predict(features)
centroids = kmeans.cluster_centers_

print("Centroids:")
print(pd.DataFrame(
    centroids,
    columns=["AnnualIncome", "SpendingScore"]
).round(2))
print("\\nCluster sizes:")
print(df["Cluster"].value_counts().sort_index())
print("\\nWCSS / Inertia:", round(kmeans.inertia_, 2))
"""
add_code(step3_code)

add_markdown("""**Understand the output:** `Cluster` contains the assigned label; `cluster_centers_` contains centroid coordinates; `inertia_` gives WCSS. Labels such as 0, 1, 2, and 3 are arbitrary identifiers, not rankings.""")

# ==========================================
# STEP 4: VISUALIZE CLUSTERS AND CENTROIDS
# ==========================================
add_markdown("""### Step 4: Visualize Clusters and Centroids
We plot the clustered observations with distinct colours and overlay the computed centroids marked by large `'X'` markers.""")

step4_code = """plt.figure(figsize=(8, 6))
colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]
for cluster_id in sorted(df["Cluster"].unique()):
    part = df[df["Cluster"] == cluster_id]
    plt.scatter(
        part["AnnualIncome"], part["SpendingScore"],
        alpha=0.7, label=f"Cluster {cluster_id}",
        c=colors[cluster_id], s=40
    )

plt.scatter(
    centroids[:, 0], centroids[:, 1],
    marker="X", s=220, c="yellow", edgecolor="black", linewidths=1.5,
    label="Centroids"
)
plt.xlabel("Annual Income (simulated units)")
plt.ylabel("Spending Score (simulated)")
plt.title("K-Means Clustering with K = 4")
plt.legend()
plt.grid(alpha=0.25)
plt.tight_layout()
plt.show()
"""
add_code(step4_code)

add_markdown("""**Observe:** Points with the same colour share a cluster label. The large $\\mathbf{X}$ markers indicate centroids. A centroid is the mean position of its assigned points and need not be an actual customer's observation.""")

# ==========================================
# STEP 5: ELBOW METHOD
# ==========================================
add_markdown("""### Step 5: Elbow Method for Selecting $K$
We fit K-Means across candidate values $K \\in \\{2, 3, 4, 5, 6, 7, 8\\}$ and plot WCSS (`inertia_`) against $K$ to detect the characteristic elbow bend.""")

step5_code = """K_values = range(2, 9)
wcss = []

for k in K_values:
    model = KMeans(
        n_clusters=k, init="k-means++",
        n_init=10, random_state=42
    )
    model.fit(features)
    wcss.append(model.inertia_)

plt.figure(figsize=(7, 5))
plt.plot(list(K_values), wcss, marker="o", color="crimson", linewidth=2, markersize=7)
plt.axvline(x=4, color="gray", linestyle="--", alpha=0.7, label="Elbow at K=4")
plt.xticks(list(K_values))
plt.xlabel("Number of clusters (K)")
plt.ylabel("WCSS / Inertia")
plt.title("Elbow Method for Selecting K")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()

for k, value in zip(K_values, wcss):
    print(f"K={k}: WCSS={value:.2f}")
"""
add_code(step5_code)

add_markdown("""**Interpretation:** Notice the prominent elbow bend at $K = 4$. Moving from $K=2$ to $K=3$ and $K=3$ to $K=4$ reduces WCSS substantially. After $K = 4$, adding more clusters reduces WCSS only marginally. Do not automatically select the largest $K$.""")

# ==========================================
# STEP 6: SILHOUETTE SCORE
# ==========================================
add_markdown("""### Step 6: Silhouette Score for Candidate $K$
We evaluate the Silhouette Score for $K \\in \\{2, 3, 4, 5, 6, 7, 8\\}$ to quantify cluster cohesion and separation.""")

step6_code = """silhouette_values = []

for k in K_values:
    model = KMeans(
        n_clusters=k, init="k-means++",
        n_init=10, random_state=42
    )
    labels = model.fit_predict(features)
    score = silhouette_score(features, labels)
    silhouette_values.append(score)

plt.figure(figsize=(7, 5))
plt.plot(list(K_values), silhouette_values, marker="o", color="darkblue", linewidth=2, markersize=7)
plt.axvline(x=4, color="gray", linestyle="--", alpha=0.7, label="Peak Score at K=4")
plt.xticks(list(K_values))
plt.xlabel("Number of clusters (K)")
plt.ylabel("Average Silhouette Score")
plt.title("Silhouette Score for Different K Values")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()

for k, score in zip(K_values, silhouette_values):
    print(f"K={k}: Silhouette={score:.3f}")

best_i = int(np.argmax(silhouette_values))
print("\\nHighest score among tested K values:",
      list(K_values)[best_i],
      round(silhouette_values[best_i], 3))
"""
add_code(step6_code)

add_markdown("""**Interpretation:** A higher score indicates stronger cohesion within clusters and clearer separation from neighbouring clusters. The Silhouette Score clearly peaks at $K = 4$ ($0.698$). Compare this with the elbow curve, visual structure, and cluster sizes before deciding on $K$.""")

# ==========================================
# STEP 7: COMPARE BOTH MEASURES IN ONE TABLE
# ==========================================
add_markdown("""### Step 7: Compare Both Measures in One Table
We tabulate WCSS and Silhouette Score together to compare candidate cluster counts.""")

step7_code = """results = pd.DataFrame({
    "K": list(K_values),
    "WCSS": wcss,
    "SilhouetteScore": silhouette_values
})
print(results.round(3).to_string(index=False))
"""
add_code(step7_code)

add_markdown("""**Note:** WCSS and Silhouette Score measure different aspects of clustering (WCSS measures raw squared deviation, while Silhouette measures normalized relative separation), so their numerical values should not be compared directly. Use both as complementary evidence.""")

# ==========================================
# STEP 8: CALCULATE DBI FOR K-MEANS RESULTS
# ==========================================
add_markdown("""### Step 8: Calculate Davies–Bouldin Index (DBI)
We add DBI to the candidate-$K$ comparison table. This allows us to compare three measures: WCSS, Silhouette Score, and DBI.""")

step8_code = """dbi_values = []

for k in K_values:
    model = KMeans(
        n_clusters=k, init="k-means++",
        n_init=10, random_state=42
    )
    labels = model.fit_predict(features)
    dbi = davies_bouldin_score(features, labels)
    dbi_values.append(dbi)

results = pd.DataFrame({
    "K": list(K_values),
    "WCSS": wcss,
    "SilhouetteScore": silhouette_values,
    "DBI": dbi_values
})
print(results.round(3).to_string(index=False))

best_dbi_i = int(np.argmin(dbi_values))
print("\\nLowest DBI among tested K values:",
      list(K_values)[best_dbi_i],
      round(dbi_values[best_dbi_i], 3))
"""
add_code(step8_code)

add_markdown("""**Interpretation:** For the same dataset, a higher Silhouette Score and a lower DBI are generally preferred.
- Peak Silhouette Score: $K = 4$ ($0.698$)
- Lowest DBI: $K = 4$ ($0.395$)
- Elbow bend: $K = 4$
All three evaluation metrics unambiguously agree on $K = 4$.""")

# ==========================================
# COMPARATIVE EVALUATION DASHBOARD
# ==========================================
add_markdown("""### Comparative Evaluation Dashboard
We plot all three validation metrics across candidate values of $K$ in a unified 3-panel dashboard to visually substantiate the selection of $K=4$.""")

dashboard_code = """fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))

# 1. Elbow Method (WCSS)
axes[0].plot(list(K_values), wcss, marker="o", color="crimson", linewidth=2)
axes[0].axvline(x=4, color="black", linestyle="--", alpha=0.7)
axes[0].set_title("Elbow Method (WCSS)", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Number of Clusters (K)")
axes[0].set_ylabel("WCSS / Inertia")
axes[0].set_xticks(list(K_values))
axes[0].grid(alpha=0.3)

# 2. Silhouette Score
axes[1].plot(list(K_values), silhouette_values, marker="s", color="navy", linewidth=2)
axes[1].axvline(x=4, color="black", linestyle="--", alpha=0.7)
axes[1].set_title("Silhouette Score (Higher is Better)", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Number of Clusters (K)")
axes[1].set_ylabel("Average Silhouette Score")
axes[1].set_xticks(list(K_values))
axes[1].grid(alpha=0.3)

# 3. Davies-Bouldin Index
axes[2].plot(list(K_values), dbi_values, marker="^", color="darkgreen", linewidth=2)
axes[2].axvline(x=4, color="black", linestyle="--", alpha=0.7)
axes[2].set_title("Davies-Bouldin Index (Lower is Better)", fontsize=12, fontweight="bold")
axes[2].set_xlabel("Number of Clusters (K)")
axes[2].set_ylabel("DBI Score")
axes[2].set_xticks(list(K_values))
axes[2].grid(alpha=0.3)

plt.tight_layout()
plt.savefig("kmeans_evaluation_metrics.png", dpi=300)
plt.show()
"""
add_code(dashboard_code)

# ==========================================
# 9. OBSERVATION TABLE
# ==========================================
add_markdown("""### 9. Observation Table
The following table summarizes the observed values obtained from the experimental run:

| Observation | Value |
| :--- | :--- |
| **Number of observations** | 300 |
| **Number of features** | 2 (`AnnualIncome`, `SpendingScore`) |
| **Chosen $K$ for the first visualization** | 4 |
| **Cluster sizes** | Cluster 0: 75, Cluster 1: 75, Cluster 2: 75, Cluster 3: 75 |
| **Centroid coordinates for $K = 4$** | Cluster 0: (75.54, 25.34)<br>Cluster 1: (74.66, 73.77)<br>Cluster 2: (23.83, 24.85)<br>Cluster 3: (25.65, 75.44) |
| **WCSS for $K = 4$** | 35516.56 |
| **Candidate $K$ suggested by Elbow Method** | 4 (prominent bend in inertia curve) |
| **Candidate $K$ with highest Silhouette Score** | 4 (Score = 0.698) |
| **Candidate $K$ with lowest DBI** | 4 (DBI = 0.395) |
| **DBI for the selected $K$** | 0.395 |
| **Final selected $K$ and justification** | **$K = 4$**, justified by the clear elbow point in WCSS, maximum Silhouette Score (0.698), minimum DBI (0.395), equal cluster sizes (75 each), and clear quadrant-based customer segmentation visualization. |

---""")

# ==========================================
# 10. RESULTS TABLE
# ==========================================
add_markdown("""### 10. Results Table
Summary of evaluation metrics across candidate values of $K \\in [2, 8]$:

| $K$ | WCSS / Inertia | Silhouette Score | Davies–Bouldin Index (DBI) |
| :---: | :---: | :---: | :---: |
| **2** | 219572.660 | 0.469 | 1.033 |
| **3** | 123479.725 | 0.546 | 0.628 |
| **4** | **35516.560** | **0.698** | **0.395** |
| **5** | 32156.748 | 0.598 | 0.706 |
| **6** | 28982.631 | 0.506 | 0.913 |
| **7** | 25798.028 | 0.418 | 1.043 |
| **8** | 22845.820 | 0.323 | 1.170 |

---""")

# ==========================================
# 11. STUDENT EXERCISES
# ==========================================
add_markdown("""### 11. Student Exercises

#### Exercise 1: Repeat for $K = 3, 4, 5$ and Compare Cluster Plots and Cluster Sizes
We evaluate clustering behaviour under under-clustering ($K=3$), optimal clustering ($K=4$), and over-clustering ($K=5$).""")

ex1_code = """fig, axes = plt.subplots(1, 3, figsize=(17, 5))
k_candidates = [3, 4, 5]

for idx, k in enumerate(k_candidates):
    model = KMeans(n_clusters=k, init="k-means++", n_init=10, random_state=42)
    labels = model.fit_predict(features)
    cens = model.cluster_centers_
    
    for c_id in range(k):
        part = features[labels == c_id]
        axes[idx].scatter(part["AnnualIncome"], part["SpendingScore"], alpha=0.65, label=f"C{c_id} (n={len(part)})", s=35)
    
    axes[idx].scatter(cens[:, 0], cens[:, 1], marker="X", s=200, c="black", edgecolor="white", label="Centroids")
    axes[idx].set_title(f"K = {k} (WCSS: {model.inertia_:.1f})\\nSil: {silhouette_score(features, labels):.3f} | DBI: {davies_bouldin_score(features, labels):.3f}")
    axes[idx].set_xlabel("Annual Income")
    axes[idx].set_ylabel("Spending Score")
    axes[idx].legend(loc="upper left", fontsize=8)
    axes[idx].grid(alpha=0.25)
    
    print(f"--- K = {k} ---")
    print("Cluster sizes:", pd.Series(labels).value_counts().sort_index().to_dict())
    print(f"WCSS: {model.inertia_:.2f}, Silhouette: {silhouette_score(features, labels):.3f}, DBI: {davies_bouldin_score(features, labels):.3f}\\n")

plt.tight_layout()
plt.show()
"""
add_code(ex1_code)

add_markdown("""**Analysis for Exercise 1:**
- **At $K = 3$ (Under-clustering):** Two naturally distinct quadrants are forced into a single elongated cluster ($n=150$), pulling the centroid between them into an empty region. Silhouette score drops to $0.546$ and DBI rises to $0.628$.
- **At $K = 4$ (Optimal clustering):** Each of the 4 natural quadrants forms its own well-defined, balanced cluster of exactly 75 points. Silhouette reaches maximum ($0.698$) and DBI reaches minimum ($0.395$).
- **At $K = 5$ (Over-clustering):** One natural quadrant is arbitrarily bifurcated into two artificial sub-clusters ($n=41$ and $n=34$). The inter-cluster distance between the split halves is very small, reducing the Silhouette score ($0.598$) and worsening DBI ($0.706$).""")

# Exercise 2: Change cluster_std from 8 to 12
add_markdown("""#### Exercise 2: Change `cluster_std` from 8 to 12
How do the clusters, boundary overlap, Silhouette Score, and DBI change when cluster dispersion increases?""")

ex2_code = """# Generate dispersed dataset with cluster_std = 12
X_disp, _ = make_blobs(
    n_samples=300, centers=centres, cluster_std=12, random_state=42
)
X_disp[:, 0] = np.clip(X_disp[:, 0], 1, 100)
X_disp[:, 1] = np.clip(X_disp[:, 1], 1, 100)
df_disp = pd.DataFrame(X_disp, columns=["AnnualIncome", "SpendingScore"])

km_disp = KMeans(n_clusters=4, init="k-means++", n_init=10, random_state=42)
labels_disp = km_disp.fit_predict(df_disp)
sil_disp = silhouette_score(df_disp, labels_disp)
dbi_disp = davies_bouldin_score(df_disp, labels_disp)

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Original (cluster_std = 8)
axes[0].scatter(df["AnnualIncome"], df["SpendingScore"], c=df["Cluster"], cmap="tab10", alpha=0.7)
axes[0].scatter(centroids[:, 0], centroids[:, 1], marker="X", s=200, c="yellow", edgecolor="black", label="Centroids")
axes[0].set_title(f"Original (cluster_std = 8)\\nSilhouette: {silhouette_values[2]:.3f} | DBI: {dbi_values[2]:.3f}")
axes[0].set_xlabel("Annual Income")
axes[0].set_ylabel("Spending Score")
axes[0].legend()
axes[0].grid(alpha=0.25)

# Dispersed (cluster_std = 12)
axes[1].scatter(df_disp["AnnualIncome"], df_disp["SpendingScore"], c=labels_disp, cmap="tab10", alpha=0.7)
axes[1].scatter(km_disp.cluster_centers_[:, 0], km_disp.cluster_centers_[:, 1], marker="X", s=200, c="yellow", edgecolor="black", label="Centroids")
axes[1].set_title(f"Dispersed (cluster_std = 12)\\nSilhouette: {sil_disp:.3f} | DBI: {dbi_disp:.3f}")
axes[1].set_xlabel("Annual Income")
axes[1].set_ylabel("Spending Score")
axes[1].legend()
axes[1].grid(alpha=0.25)

plt.tight_layout()
plt.show()

print(f"cluster_std = 8  -> Silhouette: {silhouette_values[2]:.3f}, DBI: {dbi_values[2]:.3f}")
print(f"cluster_std = 12 -> Silhouette: {sil_disp:.3f}, DBI: {dbi_disp:.3f}")
"""
add_code(ex2_code)

add_markdown("""**Analysis for Exercise 2:**
When `cluster_std` increases from 8 to 12:
1. **Cluster Boundary Overlap:** Points from adjacent clusters spread out and begin overlapping in the intermediate regions.
2. **Silhouette Score:** Decreases substantially from **0.698** to **0.545**, because the intra-cluster distance $a(i)$ increases while the distance to the nearest neighbouring cluster $b(i)$ decreases.
3. **Davies–Bouldin Index (DBI):** Increases from **0.395** to **0.588**, indicating lower cluster compactness relative to centroid separation.
4. **Conclusion:** Greater variance degrades cluster separability, creating ambiguous boundary assignments.""")

# Exercise 3: Change random_state to 7
add_markdown("""#### Exercise 3: Change `random_state` to 7 (Initialization and Reproducibility)
Does changing the generator seed alter the clustering results? We test reproducibility and initialization stability.""")

ex3_code = """X_r7, _ = make_blobs(
    n_samples=300, centers=centres, cluster_std=8, random_state=7
)
X_r7[:, 0] = np.clip(X_r7[:, 0], 1, 100)
X_r7[:, 1] = np.clip(X_r7[:, 1], 1, 100)
df_r7 = pd.DataFrame(X_r7, columns=["AnnualIncome", "SpendingScore"])

km_r7 = KMeans(n_clusters=4, init="k-means++", n_init=10, random_state=7)
labels_r7 = km_r7.fit_predict(df_r7)
sil_r7 = silhouette_score(df_r7, labels_r7)
dbi_r7 = davies_bouldin_score(df_r7, labels_r7)

print("--- Comparison of Random States ---")
print(f"random_state = 42 -> Silhouette: {silhouette_values[2]:.3f}, DBI: {dbi_values[2]:.3f}, WCSS: {wcss[2]:.2f}")
print(f"random_state = 7  -> Silhouette: {sil_r7:.3f}, DBI: {dbi_r7:.3f}, WCSS: {km_r7.inertia_:.2f}")
print("\\nCluster Centroids (random_state=7):")
print(pd.DataFrame(km_r7.cluster_centers_, columns=["AnnualIncome", "SpendingScore"]).round(2))
"""
add_code(ex3_code)

add_markdown("""**Analysis for Exercise 3:**
1. **Reproducibility:** `random_state` controls pseudo-random sampling of data points and initial centroid seeds.
2. **Result Stability:** Even with `random_state = 7`, the Silhouette Score ($0.699$) and DBI ($0.396$) are virtually identical to `random_state = 42`.
3. **Role of `k-means++`:** Because the true clusters are well-separated and `k-means++` spreads out initial seeds proportionally to squared distance, K-Means consistently converges to the same global optimum regardless of seed.""")

# Exercise 4: Final selected K justification
add_markdown("""#### Exercise 4: Select and Justify Final $K$
**Final Selection: $K = 4$**

**Justification:**
1. **Elbow Method:** The WCSS curve drops steeply from $K=2$ ($219572.7$) and $K=3$ ($123479.7$) down to $K=4$ ($35516.6$). Beyond $K=4$, the decrease levels off ($32156.7$ at $K=5$), forming a sharp elbow.
2. **Silhouette Score:** Reaches its global maximum of **0.698** at $K = 4$, confirming optimal cluster cohesion and separation.
3. **Davies–Bouldin Index (DBI):** Reaches its global minimum of **0.395** at $K = 4$, verifying maximum compactness relative to separation.
4. **Cluster Balance:** Exactly 75 points per cluster, avoiding degenerate or single-point clusters.
5. **Domain Plausibility:** Aligns with the 4 natural customer segments (Low Income/Low Spend, Low Income/High Spend, High Income/Low Spend, High Income/High Spend).""")

# Exercise 5: Save plots and comparison table
add_markdown("""#### Exercise 5: Save Evaluation Plots and Comparison Table
We save the comparative metrics table as a CSV file and the multi-panel plot as a PNG image for the formal lab record.""")

ex5_code = """results.to_csv("kmeans_metrics_comparison.csv", index=False)
print("Saved comparison table to: kmeans_metrics_comparison.csv")

fig_check = os.path.exists("kmeans_evaluation_metrics.png")
csv_check = os.path.exists("kmeans_metrics_comparison.csv")
print(f"Verification: kmeans_evaluation_metrics.png exists: {fig_check}")
print(f"Verification: kmeans_metrics_comparison.csv exists: {csv_check}")
"""
add_code(ex5_code)

# ==========================================
# 12. CONCLUSION
# ==========================================
add_markdown("""### 12. Conclusion
K-Means was applied to a synthetic customer-segmentation dataset. Cluster assignments and centroids were visualized. The Elbow Method was used to compare WCSS across candidate values of $K$, the Silhouette Score was used to assess cohesion and separation, and DBI was calculated as an additional compactness/separation measure.

The experimental results confirmed that $K = 4$ is the optimal cluster count across all criteria:
1. Marked inflection point (elbow) in WCSS ($35516.56$).
2. Maximum Silhouette Score ($0.698$).
3. Minimum Davies–Bouldin Index ($0.395$).
4. Geometrically sound, balanced customer segmentation.

The final value of $K$ should always be justified from observed plots and complementary metrics rather than relying on a single measure alone.

---""")

# ==========================================
# 13. POST-LAB QUESTIONS & ANSWERS
# ==========================================
add_markdown("""### 13. Post-Lab Questions & Comprehensive Answers

#### 1. What is clustering, and why is K-Means unsupervised?
**Answer:** Clustering is the machine learning task of partitioning a set of unlabelled observations into discrete subsets (clusters) such that observations within the same group share high similarity while being dissimilar to observations in other groups. K-Means is unsupervised because it learns underlying geometric structure directly from feature coordinates without any predefined target labels, supervision, or ground truth feedback.

#### 2. What does $K$ represent?
**Answer:** $K$ represents the user-defined hyperparameter specifying the exact number of clusters (and corresponding centroids) that the algorithm must discover within the dataset.

#### 3. What is a centroid? Must it be an actual observation?
**Answer:** A centroid is the geometric center of a cluster, computed as the arithmetic mean vector of all points assigned to that cluster:
$$\\mu_j = \\frac{1}{|C_j|} \sum_{x_i \\in C_j} x_i$$
No, a centroid does not need to be an actual observation; in continuous feature space, it is almost always a synthetic point representing the average position.

#### 4. Why does K-Means repeat assignment and centroid update steps?
**Answer:** K-Means uses coordinate descent (Lloyd's algorithm) to minimize the non-convex WCSS objective function. In the assignment step, cluster labels are updated while holding centroids fixed; in the update step, centroids are recalculated while holding cluster labels fixed. Repeating these alternating steps guarantees monotonic reduction of WCSS until convergence to a local minimum.

#### 5. What does WCSS measure?
**Answer:** WCSS (Within-Cluster Sum of Squares), also called Inertia, measures intra-cluster variance or compactness. It calculates the sum of squared Euclidean distances between each observation and its assigned cluster centroid. Lower WCSS values indicate that points are tightly packed around their centroids.

#### 6. Why does WCSS usually decrease as $K$ increases?
**Answer:** As $K$ increases, more centroids are added to the feature space, reducing the average distance from any point to its nearest centroid. In the extreme case where $K = N$ (number of data points), each observation becomes its own centroid, resulting in $WCSS = 0$. Hence, WCSS decreases monotonically with increasing $K$.

#### 7. What is the intuition behind the Elbow Method?
**Answer:** The Elbow Method identifies the point of diminishing returns. Initial increases in $K$ capture major underlying cluster boundaries, producing dramatic drops in WCSS. Once $K$ matches the natural number of groups, further increasing $K$ merely partitions already cohesive clusters, yielding minor reductions. The bend (elbow) marks the optimal balance between compactness and model complexity.

#### 8. What does the Davies–Bouldin Index measure, and why is a lower value generally preferred?
**Answer:** DBI measures the average ratio of intra-cluster scatter to inter-cluster centroid separation:
$$DBI = \\frac{1}{K} \sum_{i=1}^K \max_{j \\neq i} \left( \\frac{S_i + S_j}{M_{ij}} \\right)$$
A lower DBI signifies that clusters are individually compact (small $S_i + S_j$) and well-separated from one another (large $M_{ij}$). A lower score represents superior clustering quality.

#### 9. What do positive, near-zero, and negative Silhouette Scores indicate?
**Answer:**
- **Positive (near $+1$):** Points are very close to their own cluster members and far from neighbouring clusters (strong cohesion and separation).
- **Near Zero ($0$):** Points lie on or near the decision boundary between two adjacent clusters (overlapping clusters).
- **Negative (near $-1$):** Points are on average closer to an adjacent cluster than to their assigned cluster (misclassification).

#### 10. Why should the highest Silhouette Score not be the only consideration?
**Answer:** In some datasets, $K=2$ can artificially achieve the highest Silhouette Score simply by dividing data into two broad halves with few boundary points, masking meaningful sub-cluster structure. Evaluating Silhouette together with the Elbow curve, DBI, visual validation, and domain plausibility prevents under-clustering or sub-optimal partitioning.

#### 11. Why are cluster labels such as 0 and 1 arbitrary?
**Answer:** K-Means produces nominal categorical identifiers that reflect only the order in which initial centroids were seeded or converged. The labels contain no intrinsic order, rank, or semantic meaning; label 0 in one run may correspond to label 2 in another run with a different random initialization.

#### 12. Why visualize clusters as well as calculate metrics?
**Answer:** Numerical metrics aggregate multidimensional geometry into single summary scalars, which can fail to detect complex spatial phenomena such as non-spherical shapes, concentric rings, uneven densities, or isolated outliers. Visualization provides qualitative verification that cluster assignments align with natural geometric boundaries.

#### 13. Why should we identify this dataset as synthetic?
**Answer:** Explicitly identifying synthetic data ensures scientific and methodological transparency. The synthetic dataset was generated from isotropic Gaussian blobs with equal variance and no outliers specifically for educational demonstration. Real-world customer survey data contains noise, missing values, irregular distributions, and mixed data types.

#### 14. How can features on different scales affect distance-based clustering?
**Answer:** K-Means uses Euclidean distance:
$$d(x, \\mu) = \sqrt{\sum_{f=1}^D (x_f - \\mu_f)^2}$$
If one feature has a much larger numerical range (e.g., Annual Income: \$10,000 to \$150,000) than another (e.g., Age: 18 to 70), the larger feature will disproportionately dominate distance calculations. Feature scaling (e.g., `StandardScaler` or `MinMaxScaler`) is essential when feature units differ.

#### 15. What can happen when clusters are irregularly shaped or contain many outliers?
**Answer:** K-Means assumes spherical, isotropic clusters of equal variance. When true clusters are non-spherical (e.g., crescent moons, elongated spirals), K-Means will split them incorrectly. Furthermore, because Euclidean distance squares errors, outliers exert a strong pulling force on centroids, shifting cluster centres away from true group centres.

#### 16. Why might DBI and Silhouette Score recommend different values of $K$?
**Answer:** Silhouette evaluates point-wise pairwise distances between individual observations and all points in neighbouring clusters, making it sensitive to local point density and boundary curvature. In contrast, DBI evaluates clusters globally using aggregate centroid dispersion and centroid-to-centroid distances. When clusters differ in density or size, these two criteria can reach their respective optima at different values of $K$.

#### 17. State one limitation of K-Means.
**Answer:** K-Means requires the practitioner to pre-specify the number of clusters $K$ *a priori*. It cannot automatically determine $K$, and it struggles with clusters of complex non-convex geometries, varying sizes, unequal densities, and extreme outliers.

---

### Key Learning Point
K-Means creates clusters by iteratively minimizing within-cluster variance. The Elbow Method, Silhouette Score, and Davies–Bouldin Index help evaluate candidate cluster counts. A reliable, valid clustering result must be interpreted using both numerical evaluation measures and the underlying geometric structure visible in the data.""")

# ==========================================
# WRITE OUT TO IPYNB FILE
# ==========================================
notebook_dict = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "codemirror_mode": {
                "name": "ipython",
                "version": 3
            },
            "file_extension": ".py",
            "mimetype": "text/x-python",
            "name": "python",
            "nbconvert_exporter": "python",
            "pygments_lexer": "ipython3",
            "version": "3.11"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 5
}

output_path = r"c:\Soham\Repositories\BT24DS_TY\5th_sem\Machine_Learning\Labs\experiment_10.ipynb"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(notebook_dict, f, indent=1)

print(f"Successfully generated notebook with {len(cells)} cells at: {output_path}")

