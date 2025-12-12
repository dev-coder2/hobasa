"""
Visualization and graph generation.
"""
import json
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import matplotlib.patches as mpatches
from pathlib import Path
from typing import Dict, List
from ..models import TopicMap, ReferenceType


class TopicVisualizer:
    """Generate visualizations for topic maps"""
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(exist_ok=True)
    
    def create_cross_reference_graph(self, topic_map: TopicMap, output_file: str = "cross_reference_graph.pdf"):
        """
        Create visual graph of topic cross-references.
        
        Args:
            topic_map: Complete topic map
            output_file: Output filename
        """
        # Create directed graph
        G = nx.DiGraph()
        
        # Add nodes
        for topic_id, topic in topic_map.topics.items():
            # Calculate node size based on references
            ref_count = len(topic.references_to) + len(topic.referenced_by)
            node_size = 1000 + (ref_count * 200)
            
            G.add_node(
                topic_id,
                title=topic.title or "Untitled",
                size=node_size,
                is_root=topic.parent_id is None
            )
        
        # Add edges with colors based on reference type
        edge_colors = {
            ReferenceType.PARENT_CHILD: '#2E86AB',  # Blue
            ReferenceType.CROSS_REFERENCE: '#A23B72',  # Purple
            ReferenceType.FORWARD_REFERENCE: '#F18F01',  # Orange
            ReferenceType.BACKWARD_REFERENCE: '#C73E1D',  # Red
            ReferenceType.SEE_ALSO: '#6A994E',  # Green
        }
        
        edges_by_type = {ref_type: [] for ref_type in ReferenceType}
        
        for ref in topic_map.references:
            if ref.source_topic_id in G.nodes and ref.target_topic_id in G.nodes:
                G.add_edge(ref.source_topic_id, ref.target_topic_id, type=ref.reference_type)
                edges_by_type[ref.reference_type].append((ref.source_topic_id, ref.target_topic_id))
        
        # Create figure
        fig, ax = plt.subplots(figsize=(20, 16))
        
        # Calculate layout
        try:
            pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
        except:
            pos = nx.circular_layout(G)
        
        # Draw nodes
        node_sizes = [G.nodes[node].get('size', 1000) for node in G.nodes()]
        node_colors = ['#FFD700' if G.nodes[node].get('is_root') else '#87CEEB' for node in G.nodes()]
        
        nx.draw_networkx_nodes(
            G, pos,
            node_size=node_sizes,
            node_color=node_colors,
            alpha=0.8,
            ax=ax
        )
        
        # Draw edges by type
        for ref_type, edges in edges_by_type.items():
            if edges:
                nx.draw_networkx_edges(
                    G, pos,
                    edgelist=edges,
                    edge_color=edge_colors[ref_type],
                    alpha=0.6,
                    arrows=True,
                    arrowsize=15,
                    width=2,
                    connectionstyle='arc3,rad=0.1',
                    ax=ax
                )
        
        # Draw labels
        labels = {node: node for node in G.nodes()}
        nx.draw_networkx_labels(
            G, pos,
            labels,
            font_size=8,
            font_weight='bold',
            ax=ax
        )
        
        # Create legend
        legend_elements = [
            mpatches.Patch(color='#FFD700', label='Root Topics'),
            mpatches.Patch(color='#87CEEB', label='Child Topics'),
        ]
        
        for ref_type, color in edge_colors.items():
            legend_elements.append(
                mpatches.Patch(color=color, label=ref_type.value.replace('_', ' ').title())
            )
        
        ax.legend(handles=legend_elements, loc='upper left', fontsize=10)
        
        ax.set_title('Topic Cross-Reference Graph', fontsize=16, fontweight='bold', pad=20)
        ax.axis('off')
        
        # Save
        output_path = self.output_dir / output_file
        plt.tight_layout()
        plt.savefig(output_path, format='pdf', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Cross-reference graph saved to {output_path}")
    
    def create_hierarchy_tree(self, topic_map: TopicMap, output_file: str = "topic_hierarchy.pdf"):
        """
        Create hierarchical tree visualization.
        
        Args:
            topic_map: Complete topic map
            output_file: Output filename
        """
        # Create tree graph
        G = nx.DiGraph()
        
        # Add nodes and parent-child edges
        for topic_id, topic in topic_map.topics.items():
            G.add_node(topic_id, title=topic.title or "Untitled")
            
            if topic.parent_id and topic.parent_id in topic_map.topics:
                G.add_edge(topic.parent_id, topic_id)
        
        # Get root nodes
        roots = [node for node in G.nodes() if G.in_degree(node) == 0]
        
        if not roots:
            print("No hierarchical structure found")
            return
        
        # Create figure
        fig, ax = plt.subplots(figsize=(24, 18))
        
        # Use hierarchical layout
        try:
            pos = nx.nx_agraph.graphviz_layout(G, prog='dot')
        except:
            # Fallback to simple layout
            pos = self._hierarchical_layout(G, roots)
        
        # Draw
        nx.draw_networkx_nodes(G, pos, node_size=2000, node_color='#90EE90', alpha=0.9, ax=ax)
        nx.draw_networkx_edges(G, pos, arrows=True, arrowsize=20, width=2, edge_color='#555555', ax=ax)
        
        labels = {node: f"{node}\n{G.nodes[node]['title'][:20]}" for node in G.nodes()}
        nx.draw_networkx_labels(G, pos, labels, font_size=7, font_weight='bold', ax=ax)
        
        ax.set_title('Topic Hierarchy Tree', fontsize=16, fontweight='bold', pad=20)
        ax.axis('off')
        
        # Save
        output_path = self.output_dir / output_file
        plt.tight_layout()
        plt.savefig(output_path, format='pdf', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Hierarchy tree saved to {output_path}")
    
    def _hierarchical_layout(self, G, roots):
        """Create a simple hierarchical layout"""
        pos = {}
        level_width = {}
        
        def assign_levels(node, level=0):
            if node not in pos:
                if level not in level_width:
                    level_width[level] = 0
                
                pos[node] = (level_width[level], -level)
                level_width[level] += 1
                
                for child in G.successors(node):
                    assign_levels(child, level + 1)
        
        for root in roots:
            assign_levels(root)
        
        return pos
    
    def create_statistics_chart(self, stats: Dict, output_file: str = "topic_statistics.pdf"):
        """
        Create visualization of topic statistics.
        
        Args:
            stats: Statistics dictionary
            output_file: Output filename
        """
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Topic Map Statistics', fontsize=16, fontweight='bold')
        
        # Chart 1: Overview statistics
        ax1 = axes[0, 0]
        categories = ['Total Topics', 'Root Topics', 'Leaf Topics', 'With Children']
        values = [
            stats['total_topics'],
            stats['root_topics'],
            stats['leaf_topics'],
            stats['topics_with_children']
        ]
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A']
        ax1.bar(categories, values, color=colors, alpha=0.8)
        ax1.set_ylabel('Count', fontsize=12)
        ax1.set_title('Topic Overview', fontsize=14, fontweight='bold')
        ax1.tick_params(axis='x', rotation=15)
        
        # Chart 2: Reference types
        ax2 = axes[0, 1]
        if stats.get('reference_types'):
            ref_types = list(stats['reference_types'].keys())
            ref_counts = list(stats['reference_types'].values())
            ax2.pie(ref_counts, labels=ref_types, autopct='%1.1f%%', startangle=90)
            ax2.set_title('Reference Type Distribution', fontsize=14, fontweight='bold')
        
        # Chart 3: Depth analysis
        ax3 = axes[1, 0]
        ax3.text(0.5, 0.6, f"Max Depth: {stats['max_depth']}", 
                ha='center', va='center', fontsize=16, fontweight='bold')
        ax3.text(0.5, 0.4, f"Avg Depth: {stats['avg_depth']:.2f}", 
                ha='center', va='center', fontsize=16)
        ax3.set_xlim(0, 1)
        ax3.set_ylim(0, 1)
        ax3.axis('off')
        ax3.set_title('Hierarchy Depth', fontsize=14, fontweight='bold')
        
        # Chart 4: Most referenced topics
        ax4 = axes[1, 1]
        if stats.get('most_referenced'):
            top_topics = [t[0] for t in stats['most_referenced'][:5]]
            ref_counts = [t[1] for t in stats['most_referenced'][:5]]
            ax4.barh(top_topics, ref_counts, color='#9B59B6', alpha=0.8)
            ax4.set_xlabel('Reference Count', fontsize=12)
            ax4.set_title('Most Referenced Topics', fontsize=14, fontweight='bold')
            ax4.invert_yaxis()
        
        # Save
        output_path = self.output_dir / output_file
        plt.tight_layout()
        plt.savefig(output_path, format='pdf', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Statistics chart saved to {output_path}")
