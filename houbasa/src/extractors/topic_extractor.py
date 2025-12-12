"""
Topic extraction from document text.
"""
import re
from typing import List, Dict, Tuple, Optional
from ..models import Topic, TopicLocation


class TopicExtractor:
    """Extract topics from document text"""
    
    # Comprehensive topic patterns (order matters - most specific first!)
    TOPIC_PATTERNS = [
        # Decimal topics: 1.1, 1.2, 5.3.2, etc. (MUST come before standard!)
        (r'(?:^|\n)\s*(?:Topic\s+)?(\d+\.\d+(?:\.\d+)*)(?:\s*\.|:|\s)\s*([^\n]+)', 'decimal'),
        # Letter subtopics: 5.1.a, 5.1.b, etc.
        (r'(?:^|\n)\s*(?:Topic\s+)?(\d+(?:\.\d+)*\.[a-z])(?:\.|:|\))\s*([^\n]+)', 'letter'),
        # Section/Chapter style: Section 5.1, Chapter 3.2
        (r'(?:^|\n)\s*(?:Section|Chapter|Part|SECTION|CHAPTER|PART)\s+(\d+(?:\.\d+)*)(?:\s*\.|:|\s)\s*([^\n]+)', 'section'),
        # Standard numbered topics with optional "Topic" prefix
        (r'(?:^|\n)\s*(?:Topic\s+)?(\d+)(?:\s*\.|:|\s)\s*([^\n]+)', 'standard'),
        # Parenthetical topics: (a), (b), (i), (ii)
        (r'(?:^|\n)\s*\(([a-z]|[ivx]+)\)\s*([^\n]+)', 'parenthetical'),
    ]
    
    def __init__(self):
        self.compiled_patterns = [
            (re.compile(pattern, re.IGNORECASE | re.MULTILINE), ptype) 
            for pattern, ptype in self.TOPIC_PATTERNS
        ]
    
    def extract_topics(self, text: str, metadata: Optional[Dict] = None) -> List[Topic]:
        """
        Extract all topics from text.
        
        Args:
            text: Document text
            metadata: Optional metadata (page numbers, etc.)
            
        Returns:
            List of Topic objects
        """
        topics = []
        seen_ids = set()
        
        for pattern, pattern_type in self.compiled_patterns:
            for match in pattern.finditer(text):
                topic_id = match.group(1).strip()
                topic_title = match.group(2).strip() if len(match.groups()) > 1 else ""
                
                # Skip duplicates
                if topic_id in seen_ids:
                    continue
                
                # Normalize topic ID
                topic_id = self._normalize_topic_id(topic_id, pattern_type)
                seen_ids.add(topic_id)
                
                # Find topic content (text until next topic or end)
                content_start = match.end()
                content_end = self._find_content_end(text, content_start)
                content = text[content_start:content_end].strip()
                
                # Create topic location
                location = TopicLocation(
                    char_start=match.start(),
                    char_end=content_end
                )
                
                # Create topic
                topic = Topic(
                    id=topic_id,
                    title=topic_title,
                    content=content,
                    location=location,
                    metadata={"pattern_type": pattern_type}
                )
                
                topics.append(topic)
        
        # Sort topics by position in document
        topics.sort(key=lambda t: t.location.char_start or 0)
        
        return topics
    
    def _normalize_topic_id(self, topic_id: str, pattern_type: str) -> str:
        """Normalize topic ID to consistent format"""
        # Remove extra whitespace
        topic_id = topic_id.strip()
        
        # Handle parenthetical topics
        if pattern_type == 'parenthetical':
            return topic_id
        
        return topic_id
    
    def _find_content_end(self, text: str, start_pos: int, max_length: int = 10000) -> int:
        """Find the end position of topic content"""
        # Look for next topic pattern
        search_text = text[start_pos:start_pos + max_length]
        
        # Find earliest next topic
        earliest_pos = len(search_text)
        
        for pattern, _ in self.compiled_patterns:
            match = pattern.search(search_text)
            if match and match.start() < earliest_pos:
                earliest_pos = match.start()
        
        return start_pos + earliest_pos
    
    def extract_hierarchical_structure(self, topics: List[Topic]) -> List[Topic]:
        """
        Build parent-child relationships between topics.
        
        Args:
            topics: List of topics
            
        Returns:
            Topics with parent_id and children_ids populated
        """
        # Create a map for quick lookup
        topic_map = {topic.id: topic for topic in topics}
        
        for topic in topics:
            # Determine parent based on topic ID structure
            parent_id = self._determine_parent_id(topic.id)
            
            if parent_id and parent_id in topic_map:
                topic.parent_id = parent_id
                topic_map[parent_id].children_ids.append(topic.id)
        
        return topics
    
    def _determine_parent_id(self, topic_id: str) -> Optional[str]:
        """Determine parent topic ID from topic ID"""
        # Handle decimal notation: 5.1.2 -> parent is 5.1
        if '.' in topic_id:
            parts = topic_id.rsplit('.', 1)
            parent = parts[0]
            
            # Check if last part is a letter (5.1.a -> parent is 5.1)
            if parts[1].isalpha():
                return parent
            
            # Check if last part is a number (5.1.2 -> parent is 5.1)
            if parts[1].isdigit():
                return parent
        
        return None
    
    def identify_orphan_content(self, text: str, topics: List[Topic]) -> List[Dict]:
        """
        Identify content not associated with any topic.
        
        Args:
            text: Full document text
            topics: Extracted topics
            
        Returns:
            List of orphan content segments
        """
        orphans = []
        
        if not topics:
            # Entire document is orphan content
            return [{
                "content": text,
                "start": 0,
                "end": len(text),
                "reason": "No topics found"
            }]
        
        # Sort topics by position
        sorted_topics = sorted(topics, key=lambda t: t.location.char_start or 0)
        
        # Check content before first topic
        first_topic_start = sorted_topics[0].location.char_start or 0
        if first_topic_start > 100:  # Significant content before first topic
            orphans.append({
                "content": text[:first_topic_start].strip(),
                "start": 0,
                "end": first_topic_start,
                "reason": "Content before first topic"
            })
        
        # Check gaps between topics (if significant)
        for i in range(len(sorted_topics) - 1):
            current_end = sorted_topics[i].location.char_end or 0
            next_start = sorted_topics[i + 1].location.char_start or 0
            
            gap_size = next_start - current_end
            if gap_size > 500:  # Significant gap
                gap_content = text[current_end:next_start].strip()
                if gap_content:
                    orphans.append({
                        "content": gap_content,
                        "start": current_end,
                        "end": next_start,
                        "reason": f"Large gap between Topic {sorted_topics[i].id} and {sorted_topics[i+1].id}"
                    })
        
        # Check content after last topic
        last_topic_end = sorted_topics[-1].location.char_end or 0
        if last_topic_end < len(text) - 100:  # Significant content after last topic
            orphans.append({
                "content": text[last_topic_end:].strip(),
                "start": last_topic_end,
                "end": len(text),
                "reason": "Content after last topic"
            })
        
        return orphans
