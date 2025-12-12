# System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    SEMANTIC TOPIC MAPPING SYSTEM                         │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                              INPUT LAYER                                 │
├─────────────────────────────────────────────────────────────────────────┤
│  📁 data/                                                                │
│    ├── document1.pdf                                                     │
│    ├── document2.docx                                                    │
│    └── document3.txt                                                     │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        EXTRACTION LAYER                                  │
├─────────────────────────────────────────────────────────────────────────┤
│  📄 Document Extractors                                                  │
│    ├── PDFExtractor        → Extract text from PDFs                     │
│    ├── DOCXExtractor       → Extract text from Word docs                │
│    └── TXTExtractor        → Extract text from plain text               │
│                                                                          │
│  🔍 Topic Extractor                                                      │
│    ├── Pattern Matching    → Identify topic markers                     │
│    ├── Hierarchy Builder   → Build parent-child links                   │
│    └── Content Segmenter   → Extract topic content                      │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         MAPPING LAYER                                    │
├─────────────────────────────────────────────────────────────────────────┤
│  🔗 Cross-Reference Detector                                             │
│    ├── See Also References  → "See Topic X"                             │
│    ├── Forward References   → "As detailed in Topic Y"                  │
│    ├── Backward References  → "As mentioned in Topic Z"                 │
│    └── Modification Refs    → "Modifies Topic A"                        │
│                                                                          │
│  🗺️  Topic Mapper                                                        │
│    ├── Relationship Graph   → Build complete topic graph                │
│    ├── Hierarchy Tree       → Construct tree structure                  │
│    └── Statistics Generator → Calculate metrics                         │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      INTELLIGENCE LAYER                                  │
├─────────────────────────────────────────────────────────────────────────┤
│  🤖 Ambiguity Detection Agent                                            │
│    ├── Missing Topics       → Detect gaps in sequences                  │
│    ├── Broken References    → Find invalid references                   │
│    ├── Numbering Issues     → Identify inconsistencies                  │
│    ├── Duplicate Detection  → Find duplicate topics                     │
│    ├── Boundary Analysis    → Check topic boundaries                    │
│    └── Orphan Detection     → Find isolated content                     │
│                                                                          │
│  🧠 Gemini AI Agent (Optional)                                           │
│    ├── Structure Analysis   → AI-powered insights                       │
│    ├── Gap Identification   → Suggest missing topics                    │
│    ├── Pattern Recognition  → Detect complex patterns                   │
│    └── Resolution Strategies→ AI-generated solutions                    │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      VISUALIZATION LAYER                                 │
├─────────────────────────────────────────────────────────────────────────┤
│  📊 Graph Visualizer                                                     │
│    ├── Network Diagram      → Cross-reference graph                     │
│    ├── Hierarchy Tree       → Tree visualization                        │
│    └── Statistics Charts    → Data visualizations                       │
│                                                                          │
│  📝 Report Generator                                                     │
│    ├── JSON Export          → Structured data                           │
│    ├── CSV Reports          → Tabular reports                           │
│    └── Markdown Docs        → Human-readable docs                       │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                            OUTPUT LAYER                                  │
├─────────────────────────────────────────────────────────────────────────┤
│  📁 output/                                                              │
│    ├── 📄 topic_map.json                  → Complete hierarchy          │
│    ├── 📊 ambiguity_report.csv            → Issues & resolutions        │
│    ├── 📝 navigation_agent_design.md      → Architecture docs           │
│    ├── 📈 cross_reference_graph.pdf       → Visual network              │
│    ├── 🌳 topic_hierarchy.pdf             → Tree diagram                │
│    └── 📊 topic_statistics.pdf            → Statistical charts          │
└─────────────────────────────────────────────────────────────────────────┘


DATA FLOW:
==========

1. INPUT: Documents (PDF/DOCX/TXT) → Document Extractors
2. EXTRACT: Raw text → Topic Extractor → Structured Topics
3. MAP: Topics → Cross-Reference Detector → References
4. MAP: Topics + References → Topic Mapper → Topic Map
5. ANALYZE: Topic Map → Ambiguity Agent → Issues + Resolutions
6. ENHANCE: Topic Map → Gemini Agent → AI Insights
7. VISUALIZE: Topic Map + Issues → Visualizer → PDF Graphs
8. REPORT: All Data → Report Generator → JSON/CSV/MD
9. OUTPUT: All files saved to output/


KEY ALGORITHMS:
==============

Topic Extraction:
  Input: Raw document text
  Process: 
    1. Apply multiple regex patterns
    2. Extract topic ID, title, content
    3. Determine parent-child relationships
    4. Identify content boundaries
  Output: List of Topic objects

Cross-Reference Detection:
  Input: List of topics
  Process:
    1. Search each topic for reference patterns
    2. Classify reference type (forward/backward/see-also)
    3. Extract context around reference
    4. Determine actual direction based on position
  Output: List of TopicReference objects

Ambiguity Detection:
  Input: Complete topic map
  Process:
    1. Check for missing topics in sequences
    2. Validate all references
    3. Analyze numbering consistency
    4. Detect boundary issues
    5. Calculate severity
    6. Generate resolution strategies
  Output: List of Ambiguity objects with priorities


HIDDEN TRAP HANDLER:
===================

Scenario: Topic 18.3 exists, 18.2 missing, Topic 18 references 18.2

Detection Chain:
  1. Sequence Analyzer: "18.2 expected between 18.1 and 18.3"
  2. Reference Validator: "18 → 18.2 but 18.2 doesn't exist"
  3. Ambiguity Agent: Flags as BROKEN_REFERENCE (HIGH severity)

Resolution Options:
  → Create placeholder for 18.2
  → Update reference in Topic 18
  → Flag for manual source review
  → Document in ambiguity report


EXTENSIBILITY:
=============

Add New Document Format:
  1. Create new extractor in src/extractors/
  2. Inherit from DocumentExtractor
  3. Register in get_extractor()

Add New Topic Pattern:
  1. Edit src/config.py
  2. Add regex to TOPIC_PATTERNS
  3. Test with sample documents

Add New Ambiguity Type:
  1. Add to AmbiguityType enum
  2. Create detection method
  3. Add resolution strategy

Add New Visualization:
  1. Create method in TopicVisualizer
  2. Use NetworkX + Matplotlib
  3. Export as PDF
```
