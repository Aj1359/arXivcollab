import os
import shutil
import glob

# Organizing data and results into subject-specific folders and an overall folder
ROOT_DIR = "."
DATA_DIR = os.path.join(ROOT_DIR, "data")
RESULTS_DIR = os.path.join(ROOT_DIR, "results")
OVERALL_RESULTS = os.path.join(RESULTS_DIR, "overall")
OVERALL_DATA = os.path.join(DATA_DIR, "overall")

os.makedirs(OVERALL_RESULTS, exist_ok=True)
os.makedirs(OVERALL_DATA, exist_ok=True)

SUBJECTS = ["physics", "cs", "math", "qbio", "qfin", "stat", "eess", "econ"]

def move_if_exists(src, dest_dir):
    if os.path.exists(src):
        os.makedirs(dest_dir, exist_ok=True)
        shutil.move(src, os.path.join(dest_dir, os.path.basename(src)))

# Move overall files
for f in ["subject_comparison.csv", "final_analysis.csv", "bridge_authors.csv", "community_subject_analysis.csv", "clustering_comparison.png", "density_comparison.png"]:
    move_if_exists(os.path.join(DATA_DIR, f), OVERALL_DATA)
    move_if_exists(os.path.join(RESULTS_DIR, f), OVERALL_RESULTS)

for f in ["multidisciplinary_network.png", "combined_graph.gexf", "combined_graph_with_subjects.gexf", "combined_network.png", "final_components.png", "final_communities.png", "final_density.png"]:
    move_if_exists(os.path.join(DATA_DIR, f), OVERALL_DATA)

if os.path.exists(os.path.join(RESULTS_DIR, "minority_majority")):
    shutil.move(os.path.join(RESULTS_DIR, "minority_majority"), os.path.join(OVERALL_RESULTS, "minority_majority"))
if os.path.exists(os.path.join(RESULTS_DIR, "3d_viz")):
    shutil.move(os.path.join(RESULTS_DIR, "3d_viz"), os.path.join(OVERALL_RESULTS, "3d_viz"))

# Move subject-specific files
for subj in SUBJECTS:
    r_subj = os.path.join(RESULTS_DIR, subj)
    d_subj = os.path.join(DATA_DIR, subj)
    os.makedirs(r_subj, exist_ok=True)
    os.makedirs(d_subj, exist_ok=True)

    # Data files
    for pat in [f"{subj}_*.csv", f"{subj}_*.png", f"{subj}_*.gexf"]:
        for f in glob.glob(os.path.join(DATA_DIR, pat)):
            shutil.move(f, os.path.join(d_subj, os.path.basename(f)))
            
    # Result files
    for pat in [f"{subj}_*.csv", f"{subj}_*.png"]:
        for f in glob.glob(os.path.join(RESULTS_DIR, pat)):
            shutil.move(f, os.path.join(r_subj, os.path.basename(f)))

print("Successfully organized all files into individual subject folders and an overall folder.")
