"""
Convert all GEXF graphs to PNG and HTML visualizations for community detection
"""

import os
import networkx as nx
import matplotlib.pyplot as plt
from pathlib import Path
from pyvis.network import Network
import warnings

warnings.filterwarnings('ignore')

# Define GEXF file paths to convert
gexf_files = {
    # Subject-specific graphs from data folder
    'cs': 'data/cs/cs_graph.gexf',
    'econ': 'data/econ/econ_graph.gexf',
    'eess': 'data/eess/eess_graph.gexf',
    'math': 'data/math/math_graph.gexf',
    'physics': 'data/physics/physics_graph.gexf',
    'qbio': 'data/qbio/qbio_graph.gexf',
    'qfin': 'data/qfin/qfin_graph.gexf',
    'stat': 'data/stat/stat_graph.gexf',
    
    # Overall combined graphs
    'combined_graph': 'data/overall/combined_graph.gexf',
    'combined_graph_with_subjects': 'data/overall/combined_graph_with_subjects.gexf',
    
    # Community detection graphs from results folder
    'cs_community': 'results/cs_community_graph.gexf',
    'econ_community': 'results/econ_community_graph.gexf',
    'eess_community': 'results/eess_community_graph.gexf',
    'math_community': 'results/math_community_graph.gexf',
    'physics_community': 'results/physics_community_graph.gexf',
    'qbio_community': 'results/qbio_community_graph.gexf',
    'qfin_community': 'results/qfin_community_graph.gexf',
    'stat_community': 'results/stat_community_graph.gexf',
}

# Create output directories
output_dir = 'visualizations'
os.makedirs(output_dir, exist_ok=True)
os.makedirs(f'{output_dir}/png', exist_ok=True)
os.makedirs(f'{output_dir}/html', exist_ok=True)

def create_png_visualization(G, filename):
    """Create a PNG visualization of the graph"""
    try:
        # Skip empty graphs
        if G.number_of_nodes() == 0:
            print(f'⚠ PNG skipped (empty graph): {filename}')
            return True
        
        plt.figure(figsize=(16, 12))
        
        # Use spring layout for better visualization
        # For large graphs, use fewer iterations
        iterations = 20 if G.number_of_nodes() > 5000 else 50
        pos = nx.spring_layout(G, k=2, iterations=iterations, seed=42)
        
        # Get node colors if available (for communities)
        if G.number_of_nodes() > 0 and 'color' in G.nodes[list(G.nodes())[0]]:
            node_colors = [G.nodes[node].get('color', '#1f77b4') for node in G.nodes()]
        else:
            # Color by degree centrality
            degree_centrality = nx.degree_centrality(G)
            node_colors = [degree_centrality[node] for node in G.nodes()]
        
        # Adjust node size based on graph size
        node_size = 50 if G.number_of_nodes() > 5000 else 300
        
        # Draw network
        nodes = nx.draw_networkx_nodes(
            G, pos,
            node_color=node_colors,
            node_size=node_size,
            cmap=plt.cm.viridis if isinstance(node_colors[0], float) else None,
            alpha=0.8
        )
        
        nx.draw_networkx_edges(G, pos, alpha=0.3, width=0.5)
        
        # Draw labels for important nodes (high degree)
        if len(G.nodes()) < 100:  # Only label if not too many nodes
            nx.draw_networkx_labels(G, pos, font_size=8, font_weight='bold')
        
        plt.title(f'Network Visualization: {filename}', fontsize=16, fontweight='bold')
        plt.axis('off')
        plt.tight_layout()
        
        output_path = f'{output_dir}/png/{filename}.png'
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f'✓ PNG created: {output_path}')
        return True
    except Exception as e:
        print(f'✗ Error creating PNG for {filename}: {str(e)}')
        return False

def create_html_visualization(G, filename):
    """Create an interactive HTML visualization of the graph"""
    try:
        # Skip empty graphs
        if G.number_of_nodes() == 0:
            print(f'⚠ HTML skipped (empty graph): {filename}')
            return True
        
        # Create network
        net = Network(height='900px', width='100%', directed=False)
        net.from_nx(G)
        
        # Configure physics and appearance
        net.show_buttons(filter_=['physics', 'interaction', 'selection'])
        
        # Set output path
        output_path = f'{output_dir}/html/{filename}.html'
        net.show(output_path)
        
        print(f'✓ HTML created: {output_path}')
        return True
    except Exception as e:
        print(f'✗ Error creating HTML for {filename}: {str(e)}')
        return False

def main():
    print("=" * 70)
    print("GEXF to PNG and HTML Conversion")
    print("=" * 70)
    
    successful = 0
    failed = 0
    
    for name, filepath in sorted(gexf_files.items()):
        if not os.path.exists(filepath):
            print(f'⚠ File not found: {filepath}')
            continue
        
        print(f"\nProcessing: {name}")
        print("-" * 70)
        
        try:
            # Load GEXF file
            G = nx.read_gexf(filepath)
            print(f'  Graph loaded: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges')
            
            # Create PNG
            png_success = create_png_visualization(G, name)
            
            # Create HTML
            html_success = create_html_visualization(G, name)
            
            if png_success and html_success:
                successful += 1
            else:
                failed += 1
                
        except Exception as e:
            print(f'✗ Error processing {filepath}: {str(e)}')
            failed += 1
    
    print("\n" + "=" * 70)
    print(f"Summary: {successful} successful, {failed} failed")
    print(f"Output directory: {output_dir}/")
    print(f"  - PNG files: {output_dir}/png/")
    print(f"  - HTML files: {output_dir}/html/")
    print("=" * 70)

if __name__ == '__main__':
    main()
