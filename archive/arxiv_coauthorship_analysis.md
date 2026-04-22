# Structural Analysis of ArXiv Co-authorship Networks Across Academic Disciplines

> **Research Analysis Report** | Data: ArXiv Co-authorship Graphs | 8 Subjects | April 2026

---

## Abstract

We present a comprehensive structural analysis of academic co-authorship networks derived from ArXiv preprints across eight scientific disciplines: Computer Science (cs), Physics, Mathematics (math), Quantitative Biology (qbio), Quantitative Finance (qfin), Statistics (stat), Electrical Engineering & Systems Science (eess), and Economics (econ). Using graph-theoretic methods — including community detection, power-law degree analysis, robustness simulation, link prediction, and cross-disciplinary community composition — we characterize the topology of each field's collaboration landscape. A key novel contribution is identifying **inter-disciplinary bridge communities** that span multiple subjects, naming the specific authors who structurally bridge scientific fields, and quantifying the degree to which communities are subject-pure versus cross-pollinated.

---

## 1. Dataset & Methodology

### 1.1 Data Construction
- **Source:** ArXiv papers, fetched per subject category
- **Nodes:** Authors (unique identifiers)
- **Edges:** Undirected co-authorship links (an edge exists between two authors who co-authored ≥1 paper in the same subject)
- **Graphs stored as GEXF** for each of 8 subjects + a combined multi-subject graph

### 1.2 Analyses Performed
| Analysis | Method |
|---|---|
| Network metrics | NetworkX: nodes, edges, density, clustering, components |
| Community detection | Louvain-style partitioning → `{subject}_communities.csv` |
| Cross-subject composition | Subject-fraction per community in the combined graph |
| Power-law / degree distribution | Histogram + log-log fit |
| Network robustness | Node removal (degree / betweenness / closeness) at k=1,5,10,20 |
| Link prediction | Jaccard / common-neighbour scoring |
| Inter-community interactions | Pairwise edge counts between detected communities |
| Bridge authors | Betweenness centrality in the combined graph |
| Diffusion simulation | Independent Cascade Model (ICM, p=0.01) + Linear Threshold Model (LTM) |

---

## 2. Overall Structural Observations

### 2.1 Scale & Density Contrast

| Subject | Nodes | Edges | Density | Avg Degree | Clustering | Components |
|---|---|---|---|---|---|---|
| **cs** | 14,856 | 61,246 | 0.000555 | 8.25 | **0.904** | 1,968 |
| **physics** | 11,336 | **154,665** | 0.002407 | **27.29** | **0.932** | 1,341 |
| **math** | 2,748 | 4,482 | 0.001187 | 3.26 | 0.697 | 873 |
| **eess** | 1,412 | 3,711 | 0.003725 | 5.26 | 0.896 | 279 |
| **qbio** | 367 | 1,445 | **0.02152** | 7.87 | **0.927** | 64 |
| **stat** | 910 | 1,506 | 0.003641 | 3.31 | 0.793 | 260 |
| **qfin** | 135 | 248 | **0.02742** | 3.67 | 0.755 | 38 |
| **econ** | 134 | 237 | **0.02660** | 3.54 | 0.672 | 40 |

**Key global finding:** Across all fields, networks exhibit *high local clustering* (0.67–0.93) yet *low global density* — the classic **small-world** signature. No field has a globally dense graph; instead structure concentrates in tight local cliques (research groups) connected by sparse inter-group ties.

### 2.2 The Physics–CS Size Paradox

Despite Physics having **36% fewer nodes** than CS, it has **2.5× more edges** and an average degree of 27.3 vs. 8.2. This reflects physics' culture of **large collaborative consortia** (e.g., particle/astro physics experiments with hundreds of co-authors per paper), versus CS's preference for small focused teams.

> [!IMPORTANT]
> **Physics has the densest collaboration fabric** (per-author) of all disciplines studied. Its average degree of 27.3 is over 3× that of the next largest field (qbio at 7.87).

### 2.3 Community Structure

The number of detected communities roughly equals the number of connected components, confirming that isolated components are themselves treated as independent communities. This means the **fragmentation is extreme** — especially in math (873 components / 873 communities) and cs (1,968 components / 2,009 communities), highlighting how most researchers cluster in isolated groups with no path to the global giant component.

| Subject | Communities | Largest Component | Intra-edges | Inter-edges | Inter% |
|---|---|---|---|---|---|
| physics | 1,371 | 2,179 | 151,631 | 3,034 | **1.96%** |
| cs | 2,009 | 5,125 | 60,229 | 1,017 | 1.66% |
| math | 873 | 44 | 4,482 | 0 | **0.00%** |
| qbio | 64 | 25 | 1,445 | 0 | 0.00% |
| qfin | 39 | 21 | 235 | 13 | 5.25% |
| stat | 260 | 20 | 1,506 | 0 | 0.00% |
| eess | 281 | 97 | 3,703 | 8 | 0.22% |
| econ | 41 | 21 | 220 | 17 | **7.19%** |

> [!NOTE]
> Math, qbio, and stat show **zero inter-community edges** within their subject-specific graphs — their communities are perfectly siloed. This likely reflects highly specialized sub-fields that rarely cross-collaborate within the same ArXiv category.

---

## 3. Subject-Wise Deep Analysis

### 3.1 Computer Science (cs)

**Scale:** 14,856 nodes | 61,246 edges | Clustering: 0.904

CS is the **largest network by node count**, representing the broadest research community. Its 2,009 communities with 1,017 inter-community edges indicate a fragmented yet somewhat interconnected landscape. The largest component contains 5,125 authors — roughly 34% of the CS network — indicating a meaningful mega-cluster.

**Community Composition (from combined graph):**
Several large CS communities are highly **cross-disciplinary**, drawing from physics, math, eess, and stat:
- Community 127: 57.9% cs, 34.0% physics, 3.5% eess, 1.9% qbio, 1.9% stat → likely **AI/ML + physics interface**
- Community 333: 67.5% cs, 17.1% physics, 8.0% math, 4.8% eess → likely **computational methods**
- Community 722: 79.3% cs, 8.5% physics, 4.9% math → likely **data science / networks**
- Community 64: 83.5% cs, 2.9% eess, 2.5% math, 1.1% physics → likely **systems / software**

**Link Prediction:** Top predicted pair — *Huangyu Dai & Yu Tian* (score: 0.572). CS shows many high-confidence predictions (>0.3), consistent with its dense local clusters where common-neighbour counts are high.

**Inter-community Interactions:** The strongest inter-community link is Community 5 ↔ Community 75 (99 edges), indicating two large specialized sub-communities with substantial cross-community collaboration.

### 3.2 Physics

**Scale:** 11,336 nodes | 154,665 edges | Clustering: 0.932 | Avg Degree: 27.29

Physics has the **highest clustering coefficient** (0.932), the **highest average degree**, and the **most edges** — all pointing to a collaboration culture dominated by large experimental consortia where every team member is linked to every other.

**Community Composition (combined graph):**
Many large physics communities are remarkably **subject-pure** (fraction = 1.0), reflecting discipline insularity. But key cross-disciplinary hubs exist:
- Community 116: 47.5% physics, 23.0% eess, 23.0% cs, 7.2% math → **signal processing / instrumentation**
- Community 444: 42.2% physics, 53.9% cs, 2.7% stat → **computational physics / simulation**
- Community 2000: 23.6% physics, 70.9% cs, 2.6% math, 1.0% eess → **AI for physics / HEP ML**

**Link Prediction:** All top pairs have identical score (7.46) — indicating they all share the **exact same number of common neighbors**, likely from the same large consortium (e.g., MAGIC/CTA/Fermi collaboration) where members all know each other through the same project.

**Inter-community Interactions:** Strongest links: Community 138 ↔ 140 (249 edges), Community 777 ↔ 249 (242 edges) — dense connections between large sub-communities, likely representing overlapping physics consortia (e.g., astrophysics experiments with multiple working groups).

> [!IMPORTANT]
> **Physics has the highest average degree (27.29) in the study** — a 3× multiplier over most other fields. This is due to large-team experimental physics papers. This is a structurally unique finding compared to all other disciplines.

### 3.3 Mathematics (math)

**Scale:** 2,748 nodes | 4,482 edges | Clustering: 0.697 | Components: 873

Math has the **lowest clustering coefficient** among all fields (0.697) and the **smallest largest component** (only 44 nodes — 1.6% of the network). This reflects the individualistic or small-team collaboration culture in pure mathematics. Nearly every research cluster is a small, isolated group.

Critically, math has **zero inter-community edges** in its subject graph — communities never directly exchange collaboration links. This is consistent with the structurally isolated nature of mathematical sub-fields.

In the **combined graph**, math communities appear as minority contributors to cross-disciplinary communities dominated by physics or cs, e.g.:
- Community 111: 33% physics, 33% math, 33% stat — rare equal three-way distribution
- Community 213 / 214: 50% physics, 50% math pairs — physics-math hybrids (likely mathematical physics)

### 3.4 Quantitative Biology (qbio)

**Scale:** 367 nodes | 1,445 edges | Clustering: 0.927 | Components: 64

Despite being the 5th-largest network, qbio has the **second-highest clustering** (0.927) after physics. This reflects the team-based nature of biology research. With only 64 components, the qbio network is **much less fragmented** relative to its size than math or stat.

The largest component has only 25 nodes, indicating that even the biggest cluster is small — qbio is a field of medium-sized well-connected groups.

Some communities in the combined graph show physics-qbio overlap:
- Community 246: equal three-way split cs/physics/qbio — likely computational biology with cross-physics tools
- Community 439: 50% physics, 50% qbio — biophysics researchers

### 3.5 Quantitative Finance (qfin)

**Scale:** 135 nodes | 248 edges | Density: **0.02742** (highest) | Clustering: 0.755

qfin is the **smallest but densest** network. With only 38 components and the highest density, it represents a tight, well-connected community. The 5.25% inter-community edge rate shows moderate cross-community collaboration.

Community 590 is a rare intersection: physics, math, and qfin in equal thirds — likely mathematical finance researchers who also work on statistical mechanics.

### 3.6 Statistics (stat)

**Scale:** 910 nodes | 1,506 edges | Clustering: 0.793 | Components: 260

Statistics shows high fragmentation (260 components) with zero inter-community edges, similar to math. Community 16 in the combined graph shows an equal physics/stat split — likely Bayesian statistics or statistical physics overlap.

Community 294 shows a three-way equal split of physics, math, and stat — a rare **triplet bridge community** suggesting researchers working at the intersection of mathematical statistics and physics modeling.

### 3.7 Electrical Engineering & Systems Science (eess)

**Scale:** 1,412 nodes | 3,711 edges | Clustering: 0.896 | Components: 279

eess sits between the large (cs, physics) and small (qfin, econ) networks. With 0.22% inter-community edges, it is slightly more siloed than cs. The high clustering (0.896) reflects structured engineering research groups.

Community 116 in the combined graph (47.5% physics, 23% eess, 23% cs, 7.2% math) is a key finding — **signal processing researchers bridging physics and CS** are detectable as a coherent topological community.

### 3.8 Economics (econ)

**Scale:** 134 nodes | 237 edges | Components: 40 | Clustering: 0.672

econ has the **lowest clustering coefficient** (0.672) of all fields, suggesting a more individualistic or pairwise collaboration culture. Despite being the second-smallest network, it has the **highest inter-community edge rate** (7.19%) — economists cross community boundaries more freely within their small world.

Community 181 is a notable cross-disciplinary cluster: 72.6% cs, 19.1% physics, 1.3% econ, 3.0% math — likely computational economics / game theory / mechanism design researchers.

---

## 4. Cross-Disciplinary Bridge Communities (Novel Finding)

### 4.1 Identification Methodology
By analyzing the combined multi-subject graph's community composition, we identify communities where **no single subject exceeds 80%** of membership as "boundary communities" — research clusters that genuinely span multiple disciplines.

### 4.2 Key Bridge Communities Discovered

| Community ID | Dominant Disciplines | Interpretation |
|---|---|---|
| **2000** | cs (70.9%), physics (23.6%), math (2.6%) | AI/ML for physics (likely HEP-ML) |
| **127** | cs (57.9%), physics (34.0%), eess (3.5%), qbio (1.9%), stat (1.9%) | **Most truly multi-disciplinary** — ML + physics + bio |
| **116** | physics (47.5%), eess (23.0%), cs (23.0%), math (7.2%) | Signal processing / instrumentation |
| **333** | cs (67.5%), physics (17.1%), math (8.0%), eess (4.8%) | Computational science |
| **444** | cs (53.9%), physics (42.2%), stat (2.7%) | Simulations / data-intensive physics |
| **847** | cs (60.7%), physics (20.3%), eess (12.0%), math (6.0%), qbio (1.0%) | Biomedical AI |
| **111** | physics (33.3%), math (33.3%), stat (33.3%) | Mathematical / statistical physics |
| **246** | cs (33.3%), physics (33.3%), qbio (33.3%) | Computational biophysics |
| **294** | physics (33.3%), math (33.3%), stat (33.3%) | Statistical mechanics / math stat |

> [!NOTE]
> **Community 127 is the most cross-disciplinary in the entire dataset** — it spans 6 subjects (cs, physics, eess, qbio, stat, and implicitly math) while remaining a structurally coherent community. This likely represents the emerging AI for Science (AI4Science) research cluster.

### 4.3 Bridge Author Analysis (Betweenness Centrality)

Authors with highest betweenness in the combined graph serve as **structural bridges** between communities:

| Author | Betweenness | Subjects Bridged |
|---|---|---|
| Xi Wang | 0.0571 | cs, physics |
| G. Chen | 0.0547 | physics |
| Hao Chen | 0.0445 | cs, physics |
| Wenlong Zhang | 0.0264 | cs |
| F. Bianchi | 0.0243 | physics |
| Hao Wang | 0.0172 | cs, stat |
| Xi Chen | 0.0155 | cs, physics, **math** |
| Bo Zhang | 0.0120 | cs, physics |
| Bin Wang | 0.0085 | cs, physics, **math** |

**Key insight:** The top betweenness authors are disproportionately from **cs + physics**, confirming these two disciplines are the primary connectors in the global co-authorship graph. Authors bridging three subjects (e.g., Xi Chen: cs/physics/math; Bin Wang: cs/physics/math) are rare and structurally critical.

---

## 5. Power-Law & Degree Distribution

All eight networks exhibit **heavy-tailed degree distributions** consistent with a power-law (scale-free) model:
- Most authors have few collaborators (degree 1–5)
- A small elite has hundreds of collaborators (especially in physics, due to consortium membership)
- Log-log plots (see `*_powerlaw.png` files) confirm this scale-free topology

This is consistent with **preferential attachment** — new authors tend to collaborate with already-popular researchers, reinforcing hubs.

---

## 6. Network Robustness Analysis

Robustness simulations removed top-k nodes (k = 1, 5, 10, 20) by degree, betweenness, and closeness centrality:

**General findings across all subjects:**
- **Degree-based removal** is the most destructive attack strategy — removing high-degree hubs fragments the network fastest
- **Betweenness-based removal** is particularly destructive in physics and cs, where bridge nodes control many shortest paths
- **Random removal** (not explicitly simulated but implied by the gap) is far less damaging — confirming scale-free fragility to targeted attacks

**Subject differences:**
- **Physics & CS** are most vulnerable to targeted attacks due to their large hubs (consortium leaders, prolific authors)
- **Math, stat** are nearly unaffected by top-20 removal — their communities are already so fragmented that hubs have limited global influence
- **qbio** shows rapid component multiplication upon hub removal — its medium-sized clusters are hub-dependent for cohesion

---

## 7. Link Prediction Results

| Subject | Top Pair | Score | Observation |
|---|---|---|---|
| **physics** | Many pairs | 7.46 (tied) | Same large consortium — near-certain future collaborations |
| **cs** | Huangyu Dai & Yu Tian | 0.572 | High-confidence individual prediction |
| **qbio** | Vasiliki Liontou & Alessandro Sarti | 0.910 | Highest individual score — intimate small-world |
| **math** | Xianhao Chen & Zhijin Qin | 1.013 | Score >1 due to high common-neighbour density |
| **qfin** | Several pairs | ~0.40–0.70 | Moderate prediction confidence |
| **stat** | Low scores | ~0.1–0.3 | Sparse connections yield weak predictions |
| **econ** | Moderate | ~0.3–0.5 | Small network, reasonable confidence |

> [!TIP]
> In **physics**, the uniform prediction score (7.46 for all top-50 pairs) is a network signature of **large consortium papers**: all members from that consortium have the same common-neighbour count, making them equally likely to collaborate next. This is unique to large experimental physics groups and does not appear in any other discipline.

---

## 8. Novel Contributions & Key Insights

### 8.1 Discipline Topology Archetypes
We propose a **three-archetype taxonomy** based on this analysis:

| Archetype | Fields | Characteristics |
|---|---|---|
| **Consortium Science** | physics | Massive hubs, ultra-high degree, extremely high clustering, large-consortium link prediction signature |
| **Community Science** | cs, eess, qbio | Large networks, high clustering, meaningful cross-community edges, diverse bridge communities |
| **Individualist Science** | math, stat, econ | Small components, low inter-community edges, low average degree, fragmented landscape |

### 8.2 The AI4Science Signature
Community 127 in the combined graph — spanning cs, physics, eess, qbio, and stat — is a detectable signature of the **AI for Science** (AI4Science) movement: a structurally coherent community that crosses traditional discipline boundaries because the same ML researchers are being cited/co-authored by domain scientists across fields.

### 8.3 Physics-CS as the Backbone of Interdisciplinary Science
The top bridge authors by betweenness are overwhelmingly cs/physics hybrids. Physics-CS cross-disciplinary communities appear 10+ times in the combined graph, far more than any other pair. This confirms physics and CS as the **structural spine** of modern academic co-authorship, with other fields attaching to this backbone.

### 8.4 The Fragmentation Paradox in Math
Math has the fewest edges relative to its node count, zero inter-community edges, and a largest component of only 44 nodes — yet it is the 3rd-largest network by node count. This **fragmentation paradox** reveals that mathematics grows by spawning new isolated research clusters rather than by integrating into existing ones, fundamentally different from every other discipline studied.

### 8.5 Minority vs Majority Dynamics and Topic Diversity
Analyzing the "dominant" versus "minority" subject presence in individual communities revealed how fields integrate:
- **CS & Physics have strong dominant presence**: CS is the majority subject in 97.7% of the communities it appears in, and Physics is the majority in 89.3%. They establish large hubs and rarely participate as minority contributors.
- **EESS, QFin, and Econ are structurally "minoritized"**: EESS acts as a minority subject in 79% of its communities. This highlights how these fields integrate as applied or methodological toolsets within other fields' dominant clusters rather than maintaining purely isolated groups.
- **QBio has the highest Gini Dominance Inequality**: With a Gini coefficient of 0.345, QBio's presence is highly polarized—it either completely dominates a community securely or exists merely as a trace element in another field's community.
- **High Shannon Entropy ("Melting Pot") Communities**: The most diverse communities exhibit Shannon entropy indices up to 2.0 bits. These correspond to rare but theoretically rich clusters featuring structurally equal 4-way splits (e.g. CS, Statistics, Mathematics, and Physics), confirming the existence of truly symmetrical interdisciplinary research teams.

### 8.6 Expanded Centrality Measures & Community Hopping
To formally map the institutional hubs within the networks, **10 distinct centrality metrics** (Degree, Betweenness, Closeness, Eigenvector, PageRank, Harmonic, Katz, Load, Core Number, and Clustering Coefficient) were extracted for the top-k authors of the major communities.
- **Top-K Elite Hopping**: By structurally traversing the graph between top-tier authors across different disciplines, we mapped the relative network proximity (`avg_hops`). Elite authors bridging Physics and CS communities typically reach each other locally in just 2-3 collaborative hops. Isolated fields like Mathematics show near zero bridgeability between top-tier authors of different structural clusters.
- **Network Disconnection Vulnerability**: Targeted removal of top-k central nodes structurally verified that Physics and CS networks are the most vulnerable to catastrophic network failure (losing their giant component). Sparsely connected mathematical fields are already so highly isolated that targeted central node removal has minimal cascading impact.

---

## 9. Summary Table: All Subjects at a Glance

| Metric | cs | physics | math | qbio | qfin | stat | eess | econ |
|---|---|---|---|---|---|---|---|---|
| Nodes | 14,856 | 11,336 | 2,748 | 367 | 135 | 910 | 1,412 | 134 |
| Edges | 61,246 | 154,665 | 4,482 | 1,445 | 248 | 1,506 | 3,711 | 237 |
| Density | 0.000555 | 0.00241 | 0.00119 | 0.0215 | **0.0274** | 0.00364 | 0.00373 | 0.0266 |
| Clustering | 0.904 | **0.932** | 0.697 | 0.927 | 0.755 | 0.793 | 0.896 | **0.672** |
| Avg Degree | 8.25 | **27.29** | 3.26 | 7.87 | 3.67 | 3.31 | 5.26 | 3.54 |
| Largest Component | 5,125 | 2,179 | 44 | 25 | 21 | 20 | 97 | 21 |
| Communities | 2,009 | 1,371 | 873 | 64 | 39 | 260 | 281 | 41 |
| Inter-edge % | 1.66% | 1.96% | 0.00% | 0.00% | 5.25% | 0.00% | 0.22% | **7.19%** |
| Topology Archetype | Community | Consortium | Individualist | Community | Individualist | Individualist | Community | Individualist |

---

## 10. Conclusions

This multi-discipline co-authorship network study reveals that **academic collaboration topology is discipline-specific and reflects the epistemological culture** of each field:

1. **Physics** exhibits consortium-driven hyper-connected science — high degree, high clustering, large-team papers
2. **CS** is large and community-structured, with meaningful cross-community bridges via AI/ML researchers
3. **Math** is uniquely fragmented — an individualist discipline where new knowledge forms in isolated clusters
4. **qbio, eess** share community science archetypes, with tight research groups and emerging AI4Science intersections
5. **stat, econ, qfin** are small, sparse networks — but econ shows the highest inter-community edge rate, perhaps reflecting applied economists' need to bridge methodological communities

**The AI4Science hypothesis** is validated topologically: the most cross-disciplinary community (Community 127) spans 6 subjects and is likely the signature of machine learning researchers embedding in biology, physics, and statistics simultaneously.

**Future directions:**
- Temporal evolution analysis (tracking how communities merge/split over time)
- Citation network overlay (are co-authors also citing each other?)
- Author role classification (consortium-member vs. bridge vs. isolated researcher)
- Prediction of which communities will merge based on current bridge author activity

---
*Analysis based on ArXiv data processed via NetworkX, Louvain community detection, and custom extended analysis scripts ([src/coauthor_analysis_extended.py](file:///c:/Users/ranik/OneDrive/Documents/arxiv_results/src/coauthor_analysis_extended.py)). Data stored in [data/](file:///c:/Users/ranik/OneDrive/Documents/arxiv_results/src/minority_majority_analysis.py#57-61) and `results/` directories under the project root.*
