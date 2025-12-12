"""
Report generation for outputs.
"""
import json
import csv
from pathlib import Path
from typing import Dict, List
from datetime import datetime
from ..models import TopicMap, Ambiguity


class ReportGenerator:
    """Generate output reports and files"""
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(exist_ok=True)
    
    def generate_topic_map_json(self, topic_map: TopicMap, output_file: str = "topic_map.json"):
        """
        Generate topic_map.json with complete topic hierarchy.
        
        Args:
            topic_map: Complete topic map
            output_file: Output filename
        """
        output_data = {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "total_topics": len(topic_map.topics),
                "total_references": len(topic_map.references),
                "total_ambiguities": len(topic_map.ambiguities),
                **topic_map.metadata
            },
            "topics": {},
            "references": [],
            "hierarchy": {},
            "orphan_content": topic_map.orphan_content
        }
        
        # Add topics
        for topic_id, topic in topic_map.topics.items():
            output_data["topics"][topic_id] = {
                "id": topic.id,
                "title": topic.title,
                "content_preview": topic.content[:200] if topic.content else "",
                "content_length": len(topic.content),
                "parent_id": topic.parent_id,
                "children_ids": topic.children_ids,
                "references_to": topic.references_to,
                "referenced_by": topic.referenced_by,
                "location": {
                    "char_start": topic.location.char_start,
                    "char_end": topic.location.char_end,
                    "page": topic.location.page
                },
                "metadata": topic.metadata
            }
        
        # Add references
        for ref in topic_map.references:
            output_data["references"].append({
                "source": ref.source_topic_id,
                "target": ref.target_topic_id,
                "type": ref.reference_type.value,
                "context": ref.context
            })
        
        # Build hierarchy tree
        root_topics = topic_map.get_root_topics()
        for root in root_topics:
            output_data["hierarchy"][root.id] = self._build_hierarchy_tree(root, topic_map)
        
        # Save
        output_path = self.output_dir / output_file
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Topic map saved to {output_path}")
    
    def generate_ambiguity_report_csv(self, ambiguities: List[Ambiguity], output_file: str = "ambiguity_report.csv"):
        """
        Generate ambiguity_report.csv with flagged issues.
        
        Args:
            ambiguities: List of detected ambiguities
            output_file: Output filename
        """
        output_path = self.output_dir / output_file
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Header
            writer.writerow([
                'ID',
                'Type',
                'Severity',
                'Description',
                'Affected Topics',
                'Suggested Resolution',
                'Status'
            ])
            
            # Data rows
            for idx, amb in enumerate(ambiguities, 1):
                writer.writerow([
                    idx,
                    amb.type.value,
                    amb.severity,
                    amb.description,
                    ', '.join(amb.affected_topics),
                    amb.suggested_resolution or 'Manual review required',
                    'Open'
                ])
        
        print(f"✓ Ambiguity report saved to {output_path}")
    
    def generate_navigation_agent_design(self, topic_map: TopicMap, stats: Dict, output_file: str = "navigation_agent_design.md"):
        """
        Generate navigation_agent_design.md with architecture documentation.
        
        Args:
            topic_map: Complete topic map
            stats: Statistics about the map
            output_file: Output filename
        """
        content = f"""# Navigation Agent Design

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Executive Summary

This document outlines the architecture for an intelligent document navigation system built through semantic topic mapping.

## System Overview

### Document Statistics
- **Total Topics:** {stats['total_topics']}
- **Root Topics:** {stats['root_topics']}
- **Maximum Depth:** {stats['max_depth']}
- **Total References:** {stats['total_references']}
- **Detected Ambiguities:** {len(topic_map.ambiguities)}

### Topic Distribution
- Topics with children: {stats['topics_with_children']}
- Leaf topics: {stats['leaf_topics']}
- Orphan content segments: {stats['orphan_segments']}

## Architecture Components

### 1. Topic Extraction Engine

**Purpose:** Extract and identify all topics from source documents

**Capabilities:**
- Pattern-based topic detection (numbered, decimal, alphabetic)
- Hierarchical structure recognition
- Topic boundary identification
- Multi-format document support (PDF, DOCX, TXT)

**Technologies:**
- Regex pattern matching for topic identification
- Document parsers (pdfplumber, python-docx)
- Content segmentation algorithms

### 2. Relationship Mapper

**Purpose:** Build comprehensive topic relationship graphs

**Capabilities:**
- Parent-child hierarchy construction
- Cross-reference detection (forward, backward, see-also)
- Reference type classification
- Circular dependency detection

**Key Features:**
- Automatic parent-child relationship inference
- Context-aware reference classification
- Multi-level hierarchy support
- Reference deduplication

### 3. Ambiguity Detection Agent

**Purpose:** Identify and flag structural issues and inconsistencies

**Detection Capabilities:**
- Missing topics in sequences
- Broken references
- Inconsistent numbering schemes
- Duplicate topics
- Boundary ambiguities
- Orphan content

**Intelligence Features:**
- Severity classification (high/medium/low)
- Resolution strategy suggestions
- Priority-based issue categorization
- Pattern-based anomaly detection

### 4. AI-Powered Analysis (Gemini Integration)

**Purpose:** Provide intelligent insights and recommendations

**Capabilities:**
- Topic structure analysis
- Missing topic suggestions
- Ambiguity resolution strategies
- Cross-reference pattern analysis
- Document quality assessment

**Use Cases:**
- Automated document review
- Quality assurance
- Structure optimization
- Gap identification

### 5. Visualization Engine

**Purpose:** Generate visual representations of topic structures

**Outputs:**
- Cross-reference graphs (network diagrams)
- Hierarchy trees (tree layouts)
- Statistical dashboards
- Relationship maps

**Technologies:**
- NetworkX for graph construction
- Matplotlib for visualization
- PDF output generation

## Data Models

### Topic Model
```python
{{
  "id": "5.1.a",
  "title": "Topic Title",
  "content": "...",
  "parent_id": "5.1",
  "children_ids": [],
  "references_to": [],
  "referenced_by": [],
  "location": {{"char_start": 1234, "char_end": 5678}}
}}
```

### Reference Model
```python
{{
  "source_topic_id": "5",
  "target_topic_id": "12",
  "reference_type": "forward_reference",
  "context": "as detailed in Topic 12..."
}}
```

### Ambiguity Model
```python
{{
  "type": "missing_topic",
  "description": "Topic 18.2 is missing",
  "affected_topics": ["18", "18.2", "18.3"],
  "severity": "high",
  "suggested_resolution": "..."
}}
```

## Navigation Features

### Intelligent Search
- Semantic topic search
- Fuzzy matching for topic titles
- Content-based search within topics
- Cross-reference aware navigation

### Contextual Navigation
- Parent-child traversal
- Sibling navigation
- Reference following (forward/backward)
- Breadcrumb trails

### Smart Suggestions
- Related topic recommendations
- "See also" suggestions
- Missing context identification
- Alternative navigation paths

## Handling Edge Cases

### The Hidden Trap Scenario
**Problem:** Topic 18.3 exists, Topic 18.2 is missing, Topic 18 references 18.2

**Detection:**
1. Sequence analysis identifies 18.2 as expected sibling of 18.3
2. Reference analysis finds 18 → 18.2 reference
3. Ambiguity agent flags as "broken_reference" with "high" severity

**Resolution Strategy:**
1. Create placeholder for Topic 18.2
2. Flag as "Missing - Requires Review"
3. Link to both 18 (parent) and 18.3 (sibling)
4. Generate warning in navigation UI
5. Suggest manual review of source document

### Other Edge Cases

**Inconsistent Numbering:**
- Detection: Pattern analysis identifies mixed schemes
- Resolution: Normalize to dominant scheme, flag exceptions

**Circular References:**
- Detection: Graph cycle detection
- Resolution: Break cycles, maintain bidirectional links

**Orphan Content:**
- Detection: Content not assigned to any topic
- Resolution: Suggest new topic creation or merging

**Boundary Ambiguities:**
- Detection: Unusual content length (too short/long)
- Resolution: Review extraction rules, suggest topic splits/merges

## API Design

### Topic Retrieval
```python
get_topic(topic_id: str) -> Topic
get_children(topic_id: str) -> List[Topic]
get_parent(topic_id: str) -> Topic
get_siblings(topic_id: str) -> List[Topic]
```

### Navigation
```python
navigate_to(topic_id: str) -> NavigationContext
get_breadcrumb(topic_id: str) -> List[Topic]
find_path(source_id: str, target_id: str) -> List[Topic]
```

### Search
```python
search_topics(query: str) -> List[Topic]
search_content(query: str) -> List[SearchResult]
get_related(topic_id: str) -> List[Topic]
```

### Analysis
```python
get_statistics() -> Dict
get_ambiguities(severity: str = None) -> List[Ambiguity]
validate_structure() -> ValidationReport
```

## Performance Considerations

- **Lazy Loading:** Load topic content on-demand
- **Caching:** Cache frequently accessed topics and paths
- **Indexing:** Build search indices for fast lookup
- **Batch Processing:** Process documents in chunks for large files

## Future Enhancements

1. **Machine Learning Integration**
   - Topic clustering
   - Automatic topic title generation
   - Content summarization

2. **Interactive UI**
   - Web-based navigation interface
   - Real-time collaboration
   - Version tracking

3. **Advanced Analytics**
   - Document complexity scoring
   - Readability analysis
   - Topic importance ranking

4. **Multi-document Support**
   - Cross-document references
   - Document comparison
   - Unified navigation

## Conclusion

This navigation agent provides a robust foundation for intelligent document navigation through:
- Comprehensive topic extraction
- Intelligent relationship mapping
- Proactive ambiguity detection
- AI-powered analysis
- Rich visualization

The system handles complex scenarios including missing topics, broken references, and structural ambiguities while providing clear resolution strategies.
"""
        
        output_path = self.output_dir / output_file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✓ Navigation agent design saved to {output_path}")
    
    def _build_hierarchy_tree(self, topic, topic_map: TopicMap) -> Dict:
        """Recursively build hierarchy tree"""
        tree = {
            "id": topic.id,
            "title": topic.title,
            "children": []
        }
        
        for child in topic_map.get_children(topic.id):
            tree["children"].append(self._build_hierarchy_tree(child, topic_map))
        
        return tree
