"""
Data models for topics and relationships.
"""
from typing import List, Optional, Dict, Set
from pydantic import BaseModel, Field
from enum import Enum


class ReferenceType(str, Enum):
    """Types of topic references"""
    PARENT_CHILD = "parent_child"
    CROSS_REFERENCE = "cross_reference"
    FORWARD_REFERENCE = "forward"
    BACKWARD_REFERENCE = "backward"
    SEE_ALSO = "see_also"


class TopicLocation(BaseModel):
    """Location of a topic in the document"""
    page: Optional[int] = None
    line_start: Optional[int] = None
    line_end: Optional[int] = None
    char_start: Optional[int] = None
    char_end: Optional[int] = None


class Topic(BaseModel):
    """Represents a single topic in the document"""
    id: str  # e.g., "5", "5.1", "5.1.a"
    title: Optional[str] = None
    content: str = ""
    location: TopicLocation = Field(default_factory=TopicLocation)
    parent_id: Optional[str] = None
    children_ids: List[str] = Field(default_factory=list)
    references_to: List[str] = Field(default_factory=list)  # Topics this one references
    referenced_by: List[str] = Field(default_factory=list)  # Topics that reference this one
    metadata: Dict = Field(default_factory=dict)


class TopicReference(BaseModel):
    """Represents a reference between topics"""
    source_topic_id: str
    target_topic_id: str
    reference_type: ReferenceType
    context: Optional[str] = None  # Surrounding text
    location: Optional[TopicLocation] = None


class AmbiguityType(str, Enum):
    """Types of ambiguities detected"""
    MISSING_TOPIC = "missing_topic"
    INCONSISTENT_NUMBERING = "inconsistent_numbering"
    BROKEN_REFERENCE = "broken_reference"
    ORPHAN_CONTENT = "orphan_content"
    DUPLICATE_TOPIC = "duplicate_topic"
    BOUNDARY_UNCLEAR = "boundary_unclear"


class Ambiguity(BaseModel):
    """Represents an ambiguity or issue detected in the document"""
    type: AmbiguityType
    description: str
    affected_topics: List[str] = Field(default_factory=list)
    severity: str = "medium"  # low, medium, high
    suggested_resolution: Optional[str] = None
    location: Optional[TopicLocation] = None


class TopicMap(BaseModel):
    """Complete topic mapping structure"""
    topics: Dict[str, Topic] = Field(default_factory=dict)
    references: List[TopicReference] = Field(default_factory=list)
    ambiguities: List[Ambiguity] = Field(default_factory=list)
    orphan_content: List[Dict] = Field(default_factory=list)
    metadata: Dict = Field(default_factory=dict)
    
    def get_root_topics(self) -> List[Topic]:
        """Get all root-level topics (no parent)"""
        return [topic for topic in self.topics.values() if not topic.parent_id]
    
    def get_children(self, topic_id: str) -> List[Topic]:
        """Get all children of a topic"""
        if topic_id not in self.topics:
            return []
        return [self.topics[child_id] for child_id in self.topics[topic_id].children_ids 
                if child_id in self.topics]
    
    def add_topic(self, topic: Topic):
        """Add a topic to the map"""
        self.topics[topic.id] = topic
    
    def add_reference(self, reference: TopicReference):
        """Add a reference between topics"""
        self.references.append(reference)
        
        # Update topic reference lists
        if reference.source_topic_id in self.topics:
            if reference.target_topic_id not in self.topics[reference.source_topic_id].references_to:
                self.topics[reference.source_topic_id].references_to.append(reference.target_topic_id)
        
        if reference.target_topic_id in self.topics:
            if reference.source_topic_id not in self.topics[reference.target_topic_id].referenced_by:
                self.topics[reference.target_topic_id].referenced_by.append(reference.source_topic_id)
    
    def add_ambiguity(self, ambiguity: Ambiguity):
        """Add an ambiguity to the map"""
        self.ambiguities.append(ambiguity)
