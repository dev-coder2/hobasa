"""
Intelligent agent for detecting ambiguities and inconsistencies.
"""
import re
from typing import List, Dict, Set, Optional
from ..models import Topic, TopicMap, Ambiguity, AmbiguityType, TopicReference


class AmbiguityDetectionAgent:
    """Intelligent agent for detecting document ambiguities"""
    
    def __init__(self):
        self.detected_issues = []
    
    def analyze_topic_map(self, topic_map: TopicMap) -> List[Ambiguity]:
        """
        Comprehensive analysis of topic map for ambiguities.
        
        Args:
            topic_map: Complete topic map to analyze
            
        Returns:
            List of detected ambiguities
        """
        ambiguities = []
        
        # Run all detection methods
        ambiguities.extend(self._detect_missing_topics(topic_map))
        ambiguities.extend(self._detect_broken_references(topic_map))
        ambiguities.extend(self._detect_inconsistent_numbering(topic_map))
        ambiguities.extend(self._detect_duplicate_topics(topic_map))
        ambiguities.extend(self._detect_boundary_ambiguities(topic_map))
        ambiguities.extend(self._detect_orphan_references(topic_map))
        
        return ambiguities
    
    def _detect_missing_topics(self, topic_map: TopicMap) -> List[Ambiguity]:
        """
        Detect missing topics in sequences.
        
        Handles cases like:
        - Topic 18.3 exists but 18.2 is missing
        - Topic 5 → 5.1 → 5.3 (missing 5.2)
        """
        ambiguities = []
        existing_ids = set(topic_map.topics.keys())
        
        # Check for missing intermediate topics
        for topic_id in existing_ids:
            # Parse numeric components
            expected_siblings = self._get_expected_siblings(topic_id)
            
            for expected_id in expected_siblings:
                if expected_id not in existing_ids and expected_id != topic_id:
                    # Check if this missing topic is referenced anywhere
                    referenced = any(
                        ref.target_topic_id == expected_id 
                        for ref in topic_map.references
                    )
                    
                    severity = "high" if referenced else "medium"
                    
                    ambiguity = Ambiguity(
                        type=AmbiguityType.MISSING_TOPIC,
                        description=f"Topic {expected_id} is missing but appears to be part of sequence with {topic_id}",
                        affected_topics=[topic_id, expected_id],
                        severity=severity,
                        suggested_resolution=f"Verify if Topic {expected_id} exists in source document or if numbering skip is intentional"
                    )
                    
                    ambiguities.append(ambiguity)
        
        return ambiguities
    
    def _detect_broken_references(self, topic_map: TopicMap) -> List[Ambiguity]:
        """
        Detect references to non-existent topics.
        
        This is the "Hidden Trap" scenario:
        - Topic 18 references Topic 18.2
        - Topic 18.2 doesn't exist
        """
        ambiguities = []
        existing_ids = set(topic_map.topics.keys())
        
        for reference in topic_map.references:
            if reference.target_topic_id not in existing_ids:
                ambiguity = Ambiguity(
                    type=AmbiguityType.BROKEN_REFERENCE,
                    description=f"Topic {reference.source_topic_id} references non-existent Topic {reference.target_topic_id}",
                    affected_topics=[reference.source_topic_id, reference.target_topic_id],
                    severity="high",
                    suggested_resolution=f"Options: 1) Topic {reference.target_topic_id} may be mislabeled, 2) Create placeholder for missing topic, 3) Update reference in Topic {reference.source_topic_id}"
                )
                
                # Add context if available
                if reference.context:
                    ambiguity.description += f"\nContext: {reference.context[:100]}..."
                
                ambiguities.append(ambiguity)
        
        return ambiguities
    
    def _detect_inconsistent_numbering(self, topic_map: TopicMap) -> List[Ambiguity]:
        """
        Detect inconsistent numbering patterns.
        
        Examples:
        - Mix of 1, 2, 3... and I, II, III...
        - Inconsistent decimal levels (1.1, 1.2, then 1.2.1.1)
        """
        ambiguities = []
        
        # Group topics by their root/parent
        root_topics = topic_map.get_root_topics()
        
        for root in root_topics:
            # Analyze numbering scheme in this branch
            descendants = self._get_all_descendants_with_topic(root.id, topic_map)
            
            # Check for mixed numbering styles
            numbering_styles = self._analyze_numbering_styles(descendants)
            
            if len(numbering_styles) > 1:
                ambiguity = Ambiguity(
                    type=AmbiguityType.INCONSISTENT_NUMBERING,
                    description=f"Mixed numbering styles detected in Topic {root.id} branch: {', '.join(numbering_styles)}",
                    affected_topics=[t.id for t in descendants],
                    severity="medium",
                    suggested_resolution="Standardize numbering scheme throughout the branch"
                )
                ambiguities.append(ambiguity)
        
        return ambiguities
    
    def _detect_duplicate_topics(self, topic_map: TopicMap) -> List[Ambiguity]:
        """Detect duplicate topic IDs"""
        ambiguities = []
        
        # Check for duplicate titles with different IDs
        title_map = {}
        for topic_id, topic in topic_map.topics.items():
            if topic.title:
                title_lower = topic.title.lower().strip()
                if title_lower in title_map:
                    ambiguity = Ambiguity(
                        type=AmbiguityType.DUPLICATE_TOPIC,
                        description=f"Topics {title_map[title_lower]} and {topic_id} have identical titles: '{topic.title}'",
                        affected_topics=[title_map[title_lower], topic_id],
                        severity="medium",
                        suggested_resolution="Verify if these are truly distinct topics or duplicates"
                    )
                    ambiguities.append(ambiguity)
                else:
                    title_map[title_lower] = topic_id
        
        return ambiguities
    
    def _detect_boundary_ambiguities(self, topic_map: TopicMap) -> List[Ambiguity]:
        """
        Detect unclear topic boundaries.
        
        Examples:
        - Topics with very short content (< 50 chars)
        - Topics with very long content (> 10000 chars)
        - Topics whose content overlaps
        """
        ambiguities = []
        
        for topic_id, topic in topic_map.topics.items():
            content_length = len(topic.content)
            
            # Very short topics
            if content_length < 50 and content_length > 0:
                ambiguity = Ambiguity(
                    type=AmbiguityType.BOUNDARY_UNCLEAR,
                    description=f"Topic {topic_id} has very short content ({content_length} chars) - boundary may be unclear",
                    affected_topics=[topic_id],
                    severity="low",
                    suggested_resolution="Verify topic boundaries in source document"
                )
                ambiguities.append(ambiguity)
            
            # Very long topics (might contain subtopics)
            elif content_length > 10000:
                ambiguity = Ambiguity(
                    type=AmbiguityType.BOUNDARY_UNCLEAR,
                    description=f"Topic {topic_id} has very long content ({content_length} chars) - may contain undetected subtopics",
                    affected_topics=[topic_id],
                    severity="medium",
                    suggested_resolution="Review for potential subtopics or section breaks"
                )
                ambiguities.append(ambiguity)
        
        return ambiguities
    
    def _detect_orphan_references(self, topic_map: TopicMap) -> List[Ambiguity]:
        """Detect topics that are never referenced"""
        ambiguities = []
        
        # Find topics with no incoming or outgoing references (except root topics)
        for topic_id, topic in topic_map.topics.items():
            if topic.parent_id:  # Not a root topic
                has_references = (
                    len(topic.references_to) > 0 or 
                    len(topic.referenced_by) > 0 or
                    len(topic.children_ids) > 0
                )
                
                if not has_references:
                    ambiguity = Ambiguity(
                        type=AmbiguityType.ORPHAN_CONTENT,
                        description=f"Topic {topic_id} has no references to or from other topics",
                        affected_topics=[topic_id],
                        severity="low",
                        suggested_resolution="Verify if this topic is properly integrated into the document structure"
                    )
                    ambiguities.append(ambiguity)
        
        return ambiguities
    
    def _get_expected_siblings(self, topic_id: str) -> List[str]:
        """
        Get expected sibling topics based on numbering.
        
        For 5.3, expects 5.1 and 5.2
        For 5.3.b, expects 5.3.a
        """
        expected = []
        
        # Handle decimal notation
        if '.' in topic_id:
            parts = topic_id.split('.')
            last_part = parts[-1]
            prefix = '.'.join(parts[:-1])
            
            # If last part is numeric
            if last_part.isdigit():
                num = int(last_part)
                for i in range(1, num):
                    expected.append(f"{prefix}.{i}")
            
            # If last part is alphabetic
            elif last_part.isalpha() and len(last_part) == 1:
                for c in range(ord('a'), ord(last_part)):
                    expected.append(f"{prefix}.{chr(c)}")
        
        return expected
    
    def _get_all_descendants_with_topic(self, topic_id: str, topic_map: TopicMap) -> List[Topic]:
        """Get all descendant topics as Topic objects"""
        descendants = [topic_map.topics[topic_id]]
        queue = [topic_id]
        
        while queue:
            current_id = queue.pop(0)
            children = topic_map.get_children(current_id)
            
            for child in children:
                descendants.append(child)
                queue.append(child.id)
        
        return descendants
    
    def _analyze_numbering_styles(self, topics: List[Topic]) -> Set[str]:
        """Analyze numbering styles used in topics"""
        styles = set()
        
        for topic in topics:
            topic_id = topic.id
            
            # Detect style
            if re.match(r'^\d+$', topic_id):
                styles.add("numeric")
            elif re.match(r'^\d+(\.\d+)+$', topic_id):
                styles.add("decimal")
            elif re.match(r'^\d+(\.\d+)*\.[a-z]$', topic_id):
                styles.add("alphanumeric")
            elif re.match(r'^[IVX]+$', topic_id):
                styles.add("roman")
            elif re.match(r'^[a-z]$', topic_id):
                styles.add("alphabetic")
            else:
                styles.add("other")
        
        return styles
    
    def generate_resolution_strategies(self, ambiguities: List[Ambiguity]) -> Dict:
        """
        Generate comprehensive resolution strategies.
        
        Returns:
            Dictionary with categorized strategies
        """
        strategies = {
            "high_priority": [],
            "medium_priority": [],
            "low_priority": [],
            "automated_fixes": [],
            "manual_review": []
        }
        
        for amb in ambiguities:
            item = {
                "type": amb.type.value,
                "description": amb.description,
                "affected": amb.affected_topics,
                "resolution": amb.suggested_resolution
            }
            
            # Categorize by severity
            if amb.severity == "high":
                strategies["high_priority"].append(item)
            elif amb.severity == "medium":
                strategies["medium_priority"].append(item)
            else:
                strategies["low_priority"].append(item)
            
            # Categorize by fix type
            if amb.type in [AmbiguityType.BROKEN_REFERENCE, AmbiguityType.MISSING_TOPIC]:
                strategies["manual_review"].append(item)
            else:
                strategies["automated_fixes"].append(item)
        
        return strategies
