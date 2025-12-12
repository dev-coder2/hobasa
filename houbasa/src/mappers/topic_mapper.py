"""
Topic relationship mapping system.
"""
from typing import List, Dict, Set
from ..models import Topic, TopicReference, ReferenceType, TopicMap


class TopicMapper:
    """Build comprehensive topic relationship maps"""
    
    def build_topic_map(
        self, 
        topics: List[Topic], 
        references: List[TopicReference],
        orphan_content: List[Dict]
    ) -> TopicMap:
        """
        Build complete topic map with all relationships.
        
        Args:
            topics: List of extracted topics
            references: List of detected references
            orphan_content: List of orphan content segments
            
        Returns:
            Complete TopicMap object
        """
        topic_map = TopicMap()
        
        # Add all topics
        for topic in topics:
            topic_map.add_topic(topic)
        
        # Add all references
        for reference in references:
            topic_map.add_reference(reference)
        
        # Add orphan content
        topic_map.orphan_content = orphan_content
        
        # Add metadata
        topic_map.metadata = {
            "total_topics": len(topics),
            "total_references": len(references),
            "total_orphans": len(orphan_content),
            "root_topics": len(topic_map.get_root_topics())
        }
        
        return topic_map
    
    def get_topic_depth(self, topic_id: str, topic_map: TopicMap) -> int:
        """Calculate depth of topic in hierarchy (root = 0)"""
        if topic_id not in topic_map.topics:
            return -1
        
        topic = topic_map.topics[topic_id]
        depth = 0
        
        current = topic
        while current.parent_id:
            depth += 1
            if current.parent_id not in topic_map.topics:
                break
            current = topic_map.topics[current.parent_id]
        
        return depth
    
    def get_topic_path(self, topic_id: str, topic_map: TopicMap) -> List[str]:
        """Get full path from root to topic"""
        if topic_id not in topic_map.topics:
            return []
        
        path = []
        current = topic_map.topics[topic_id]
        
        while current:
            path.insert(0, current.id)
            if not current.parent_id or current.parent_id not in topic_map.topics:
                break
            current = topic_map.topics[current.parent_id]
        
        return path
    
    def get_descendants(self, topic_id: str, topic_map: TopicMap) -> List[str]:
        """Get all descendants of a topic"""
        if topic_id not in topic_map.topics:
            return []
        
        descendants = []
        queue = [topic_id]
        
        while queue:
            current_id = queue.pop(0)
            children = topic_map.get_children(current_id)
            
            for child in children:
                descendants.append(child.id)
                queue.append(child.id)
        
        return descendants
    
    def get_reference_graph(self, topic_map: TopicMap) -> Dict[str, Dict]:
        """
        Build a graph representation of topic references.
        
        Returns:
            Dictionary with nodes and edges for graph visualization
        """
        nodes = []
        edges = []
        
        # Create nodes
        for topic_id, topic in topic_map.topics.items():
            depth = self.get_topic_depth(topic_id, topic_map)
            
            nodes.append({
                "id": topic_id,
                "label": f"{topic_id}: {topic.title[:30] if topic.title else 'Untitled'}",
                "depth": depth,
                "has_children": len(topic.children_ids) > 0,
                "ref_count": len(topic.references_to) + len(topic.referenced_by)
            })
        
        # Create edges
        for reference in topic_map.references:
            edges.append({
                "source": reference.source_topic_id,
                "target": reference.target_topic_id,
                "type": reference.reference_type.value,
                "label": reference.reference_type.value.replace('_', ' ').title()
            })
        
        return {
            "nodes": nodes,
            "edges": edges
        }
    
    def analyze_topic_statistics(self, topic_map: TopicMap) -> Dict:
        """Generate statistics about the topic map"""
        stats = {
            "total_topics": len(topic_map.topics),
            "root_topics": len(topic_map.get_root_topics()),
            "topics_with_children": sum(1 for t in topic_map.topics.values() if t.children_ids),
            "leaf_topics": sum(1 for t in topic_map.topics.values() if not t.children_ids),
            "total_references": len(topic_map.references),
            "orphan_segments": len(topic_map.orphan_content),
        }
        
        # Reference type breakdown
        ref_type_counts = {}
        for ref in topic_map.references:
            ref_type = ref.reference_type.value
            ref_type_counts[ref_type] = ref_type_counts.get(ref_type, 0) + 1
        
        stats["reference_types"] = ref_type_counts
        
        # Depth analysis
        depths = [self.get_topic_depth(tid, topic_map) for tid in topic_map.topics]
        stats["max_depth"] = max(depths) if depths else 0
        stats["avg_depth"] = sum(depths) / len(depths) if depths else 0
        
        # Most referenced topics
        ref_counts = [(tid, len(t.referenced_by)) for tid, t in topic_map.topics.items()]
        ref_counts.sort(key=lambda x: x[1], reverse=True)
        stats["most_referenced"] = ref_counts[:5]
        
        return stats
