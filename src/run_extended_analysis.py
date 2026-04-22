from src.coauthor_analysis_extended import analyze_subject_extended

subjects = [
    "physics", "cs", "math", "qbio", "qfin", "stat", "eess", "econ"
]

if __name__ == '__main__':
    for s in subjects:
        try:
            analyze_subject_extended(s, results_root='results', top_k=10)
        except Exception as e:
            print(f"Error running extended analysis for {s}:", e)
