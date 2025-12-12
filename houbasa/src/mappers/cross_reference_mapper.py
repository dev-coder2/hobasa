"""
Cross-reference detection and mapping.
"""
import re
from typing import List, Dict, Tuple, Optional
from ..models import TopicReference, ReferenceType, TopicLocation, Topic


class CrossReferenceDetector:
    """Detect cross-references between topics"""
    
    # Patterns for different types of references
    CROSS_REF_PATTERNS = [
        # Section/Topic references with optional context (e.g., "in GFSAF Topic 1.2(d)", "per Section 8")
        (r'(?:in|under|per|from|of)\s+(?:\w+\s+)?(?:Topic|Section|SECTION|topic|section)\s+(\d+(?:\.\d+)*(?:\([a-z]\))?)', ReferenceType.CROSS_REFERENCE),
        # Explicit "see" references
        (r'(?:see|refer to|as (?:in|per)|refer)\s+(?:Topic|Section|SECTION)?\s*(\d+(?:\.\d+)*(?:\.[a-z])?)', ReferenceType.SEE_ALSO),
        # Forward references  
        (r'(?:as (?:detailed|discussed|mentioned|explained) in|will be discussed in)\s+(?:Topic|Section|SECTION)?\s*(\d+(?:\.\d+)*(?:\.[a-z])?)', ReferenceType.FORWARD_REFERENCE),
        # Backward references
        (r'(?:as (?:mentioned|discussed|stated|explained) (?:above|earlier|previously)|mentioned in)\s+(?:Topic|Section|SECTION)?\s*(\d+(?:\.\d+)*(?:\.[a-z])?)', ReferenceType.BACKWARD_REFERENCE),
        # Modification references
        (r'(?:modif(?:ies|y|ying)|amend(?:s|ing)?|supersede(?:s|ing)?|replac(?:es|ing)?|exempts?|applies to)\s+(?:Topic|Section|SECTION)?\s*(\d+(?:\.\d+)*(?:\.[a-z])?)', ReferenceType.BACKWARD_REFERENCE),
        # General references (standalone mentions)
        (r'(?:according to|as per|under|pursuant to)\s+(?:Topic|Section|SECTION)?\s*(\d+(?:\.\d+)*(?:\.[a-z])?)', ReferenceType.CROSS_REFERENCE),
        # Parenthetical references
        (r'\((?:see\s+)?(?:Topic|Section|SECTION)?\s*(\d+(?:\.\d+)*(?:\.[a-z])?)\)', ReferenceType.SEE_ALSO),
        # Direct Section/Topic number references (e.g., "Section 12 requirements", "Topic 2 requirements")
        (r'(?:Topic|Section|SECTION|topic|section)\s+(\d+(?:\.\d+)*)\s+(?:requirements|exemption|provisions)', ReferenceType.CROSS_REFERENCE),
    ]
    
    def __init__(self):
        self.compiled_patterns = [
            (re.compile(pattern, re.IGNORECASE), ref_type) 
            for pattern, ref_type in self.CROSS_REF_PATTERNS
        ]
    
    def detect_references(self, topics: List[Topic]) -> List[TopicReference]:
        """
        Detect all cross-references between topics.
        
        Args:
            topics: List of topics to analyze
            
        Returns:
            List of TopicReference objects
        """
        references = []
        topic_positions = {topic.id: i for i, topic in enumerate(topics)}
        
        for topic in topics:
            # Search in both title and content
            search_text = f"{topic.title or ''} {topic.content}"
            
            for pattern, ref_type in self.compiled_patterns:
                for match in pattern.finditer(search_text):
                    target_id = match.group(1).strip()
                    
                    # Determine actual reference type based on position
                    actual_ref_type = self._determine_reference_type(
                        topic.id, target_id, topic_positions, ref_type
                    )
                    
                    # Extract context
                    context = self._extract_context(search_text, match.start(), match.end())
                    
                    reference = TopicReference(
                        source_topic_id=topic.id,
                        target_topic_id=target_id,
                        reference_type=actual_ref_type,
                        context=context
                    )
                    
                    references.append(reference)
        
        # Remove duplicates
        references = self._deduplicate_references(references)
        
        return references
    
    def _determine_reference_type(
        self, 
        source_id: str, 
        target_id: str, 
        topic_positions: Dict[str, int],
        suggested_type: ReferenceType
    ) -> ReferenceType:
        """Determine the actual reference type based on position"""
        
        # If we don't have position info, use suggested type
        if source_id not in topic_positions or target_id not in topic_positions:
            return suggested_type
        
        source_pos = topic_positions[source_id]
        target_pos = topic_positions[target_id]
        
        # Override based on actual positions
        if suggested_type == ReferenceType.FORWARD_REFERENCE:
            if target_pos < source_pos:
                return ReferenceType.BACKWARD_REFERENCE
        elif suggested_type == ReferenceType.BACKWARD_REFERENCE:
            if target_pos > source_pos:
                return ReferenceType.FORWARD_REFERENCE
        
        return suggested_type
    
    def _extract_context(self, text: str, start: int, end: int, context_size: int = 100) -> str:
        """Extract surrounding context for a reference"""
        context_start = max(0, start - context_size)
        context_end = min(len(text), end + context_size)
        
        context = text[context_start:context_end]
        
        # Clean up
        context = ' '.join(context.split())
        
        return context
    
    def _deduplicate_references(self, references: List[TopicReference]) -> List[TopicReference]:
        """Remove duplicate references"""
        seen = set()
        unique_refs = []
        
        for ref in references:
            key = (ref.source_topic_id, ref.target_topic_id, ref.reference_type)
            if key not in seen:
                seen.add(key)
                unique_refs.append(ref)
        
        return unique_refs
    
    def detect_parent_child_references(self, topics: List[Topic]) -> List[TopicReference]:
        """
        Create explicit parent-child references.
        
        Args:
            topics: List of topics with parent_id set
            
        Returns:
            List of parent-child references
        """
        references = []
        
        for topic in topics:
            if topic.parent_id:
                reference = TopicReference(
                    source_topic_id=topic.id,
                    target_topic_id=topic.parent_id,
                    reference_type=ReferenceType.PARENT_CHILD,
                    context="Hierarchical relationship"
                )
                references.append(reference)
        
        return references
