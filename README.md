# ArXiv Co-authorship Network Analysis

This project provides a comprehensive analytical pipeline for studying academic collaboration networks across eight scientific disciplines on ArXiv (Physics, Computer Science, Math, Quantitative Biology, Quantitative Finance, Statistics, Electrical Engineering, and Economics).

## Project Overview

The objective is to perform a deep structural and topological analysis, identifying community hubs, investigating network robustness, and profiling authors across 10 centrality tiers. The final output is a professional-grade LaTeX research report.

## Folder Structure

- `data/`: Contains the raw ArXiv metadata and global graph snapshots.
- `results/`: Directory for discipline-specific results, including:
  - `*_powerlaw.png`: Degree distribution and power-law regression plots.
  - `*_robustness.png`: Network resilience against targeted hub removal.
  - `*_10_centralities_top_communities.csv`: Detailed centrality matrices.
  - `3d_viz/`: Interactive 3D snapshots of the network topology.
- `src/`: Core Python source code:
  - `generate_detailed_report.py`: The primary engine for generating the LaTeX (`.tex`) source.
  - `minority_majority_analysis.py`: Cross-disciplinary diversity and role metrics.
  - `visualize_3d_combined.py`: Unified global graph visualization logic.
  - `centrality_10_analysis.py`: Multi-tier centrality computation.
  - `auto_compiler.py`: Utility to handle LaTeX packages and iterative compilation.
- `archive/`: Development logs, draft scripts, and temporary working files.

## Installation & Prerequisites

### 1. Python Environment
Requires Python 3.8+ with the following libraries:
```bash
pip install pandas numpy networkx matplotlib scipy community python-louvain
```

### 2. LaTeX Environment
A full LaTeX distribution is required for report generation (e.g., MiKTeX or TeX Live).
Essential packages: `newtx`, `titlesec`, `fancyhdr`, `placeins`, `microtype`, `booktabs`, `tabularx`, `longtable`.

## Usage Instructions

### 1. Execute Analysis
To perform the full analysis for all subjects (if starting from raw data):
```bash
python src/run_extended_analysis.py
```
*Note: This will populate the `results/` folder with plots and CSV data.*

### 2. Generate the Research Paper
To generate the latest LaTeX source code based on current results:
```bash
python src/generate_detailed_report.py
```
This creates `Comprehensive_ArXiv_Report.tex` in the root directory.

### 3. Compile the PDF
Run the compiler (requires `pdflatex` in PATH):
```bash
pdflatex Comprehensive_ArXiv_Report.tex
pdflatex Comprehensive_ArXiv_Report.tex
```
*Tip: Running twice ensures Table of Contents and figure labeling are resolved correctly.*

---
Created for ArXiv Network Science Research Submission.
