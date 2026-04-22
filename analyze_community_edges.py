"""
Analyze inter and intra community edges across all subjects
"""

import pandas as pd
import os
from pathlib import Path

# Define subjects and their community edge files
subjects = ['cs', 'econ', 'eess', 'math', 'physics', 'qbio', 'qfin', 'stat']

results = []
max_intra_overall = {'subject': None, 'community': None, 'value': 0}
max_inter_overall = {'subject': None, 'community': None, 'value': 0}

print("=" * 90)
print("COMMUNITY EDGE ANALYSIS ACROSS SUBJECTS")
print("=" * 90)

for subject in subjects:
    filepath = f'results/{subject}/{subject}_community_edges.csv'
    
    if not os.path.exists(filepath):
        print(f"\n✗ File not found: {filepath}")
        continue
    
    print(f"\n{subject.upper()}")
    print("-" * 90)
    
    df = pd.read_csv(filepath)
    
    # Find max intra edges
    max_intra_idx = df['intra_edges'].idxmax()
    max_intra_community = df.loc[max_intra_idx]
    
    # Find max inter edges
    max_inter_idx = df['inter_edges'].idxmax()
    max_inter_community = df.loc[max_inter_idx]
    
    print(f"  Total Communities: {len(df)}")
    print(f"\n  MAX INTRA EDGES:")
    print(f"    Community: {int(max_intra_community['community'])}")
    print(f"    Intra Edges: {int(max_intra_community['intra_edges'])}")
    print(f"    Inter Edges: {int(max_intra_community['inter_edges'])}")
    print(f"    Total Edges: {int(max_intra_community['total_edges'])}")
    
    print(f"\n  MAX INTER EDGES:")
    print(f"    Community: {int(max_inter_community['community'])}")
    print(f"    Intra Edges: {int(max_inter_community['intra_edges'])}")
    print(f"    Inter Edges: {int(max_inter_community['inter_edges'])}")
    print(f"    Total Edges: {int(max_inter_community['total_edges'])}")
    
    # Track overall maximums
    results.append({
        'subject': subject,
        'max_intra_community': int(max_intra_community['community']),
        'max_intra_edges': int(max_intra_community['intra_edges']),
        'max_inter_community': int(max_inter_community['community']),
        'max_inter_edges': int(max_inter_community['inter_edges']),
        'total_communities': len(df)
    })
    
    if int(max_intra_community['intra_edges']) > max_intra_overall['value']:
        max_intra_overall = {
            'subject': subject,
            'community': int(max_intra_community['community']),
            'value': int(max_intra_community['intra_edges'])
        }
    
    if int(max_inter_community['inter_edges']) > max_inter_overall['value']:
        max_inter_overall = {
            'subject': subject,
            'community': int(max_inter_community['community']),
            'value': int(max_inter_community['inter_edges'])
        }

print("\n" + "=" * 90)
print("OVERALL SUMMARY")
print("=" * 90)

print(f"\nGLOBAL MAXIMUM INTRA EDGES:")
print(f"  Subject: {max_intra_overall['subject'].upper()}")
print(f"  Community: {max_intra_overall['community']}")
print(f"  Intra Edges: {max_intra_overall['value']}")

print(f"\nGLOBAL MAXIMUM INTER EDGES:")
print(f"  Subject: {max_inter_overall['subject'].upper()}")
print(f"  Community: {max_inter_overall['community']}")
print(f"  Inter Edges: {max_inter_overall['value']}")

# Create summary dataframe
summary_df = pd.DataFrame(results)
print("\n" + "=" * 90)
print("SUMMARY TABLE - ALL SUBJECTS")
print("=" * 90)
print(summary_df.to_string(index=False))

# Save summary
output_file = 'results/community_edges_summary.csv'
summary_df.to_csv(output_file, index=False)
print(f"\n✓ Summary saved to: {output_file}")
