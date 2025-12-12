"""
Main application for Semantic Topic Mapping System.
"""
import sys
from pathlib import Path
from tqdm import tqdm

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config import config
from src.models import TopicMap
from src.extractors import extract_all_documents, TopicExtractor
from src.mappers import CrossReferenceDetector, TopicMapper
from src.agents import AmbiguityDetectionAgent, GeminiAgent
from src.visualizers import TopicVisualizer, ReportGenerator


def main():
    """Main execution flow"""
    print("=" * 70)
    print("Semantic Topic Mapping System")
    print("=" * 70)
    print()
    
    # Validate configuration
    try:
        config.validate()
        print("✓ Configuration validated")
    except ValueError as e:
        print(f"❌ Configuration error: {e}")
        print("\nPlease set your GEMINI_API_KEY in the .env file")
        return
    
    # Check for documents
    data_files = list(config.DATA_DIR.glob("*"))
    doc_files = [f for f in data_files if f.suffix.lower() in ['.pdf', '.docx', '.doc', '.txt']]
    
    if not doc_files:
        print(f"\n⚠ No documents found in {config.DATA_DIR}")
        print("Please place your documents in the 'data/' folder")
        print("Supported formats: PDF, DOCX, TXT")
        return
    
    print(f"\n📁 Found {len(doc_files)} document(s) to process:")
    for doc in doc_files:
        print(f"   - {doc.name}")
    print()
    
    # Step 1: Extract documents
    print("Step 1: Extracting document text...")
    documents = extract_all_documents(config.DATA_DIR)
    
    if not documents:
        print("❌ No documents could be extracted")
        return
    
    print(f"✓ Extracted {len(documents)} document(s)")
    print()
    
    # Step 2: Extract topics
    print("Step 2: Extracting topics...")
    topic_extractor = TopicExtractor()
    all_topics = []
    
    for doc in tqdm(documents, desc="Processing documents"):
        text = doc.get('full_text', '')
        topics = topic_extractor.extract_topics(text, metadata=doc)
        
        # Build hierarchical structure
        topics = topic_extractor.extract_hierarchical_structure(topics)
        all_topics.extend(topics)
        
        print(f"   ✓ Found {len(topics)} topics in {doc['filename']}")
    
    if not all_topics:
        print("⚠ No topics found in documents")
        print("This might indicate the documents don't have clear topic markers")
    
    print(f"\n✓ Total topics extracted: {len(all_topics)}")
    print()
    
    # Step 3: Detect cross-references
    print("Step 3: Detecting cross-references...")
    ref_detector = CrossReferenceDetector()
    
    cross_references = ref_detector.detect_references(all_topics)
    parent_child_refs = ref_detector.detect_parent_child_references(all_topics)
    all_references = cross_references + parent_child_refs
    
    print(f"✓ Detected {len(cross_references)} cross-references")
    print(f"✓ Detected {len(parent_child_refs)} parent-child relationships")
    print()
    
    # Step 4: Identify orphan content
    print("Step 4: Identifying orphan content...")
    orphan_content = []
    for doc in documents:
        text = doc.get('full_text', '')
        doc_topics = [t for t in all_topics if t.metadata.get('filename') == doc['filename']]
        orphans = topic_extractor.identify_orphan_content(text, doc_topics)
        orphan_content.extend(orphans)
    
    print(f"✓ Found {len(orphan_content)} orphan content segment(s)")
    print()
    
    # Step 5: Build topic map
    print("Step 5: Building topic map...")
    mapper = TopicMapper()
    topic_map = mapper.build_topic_map(all_topics, all_references, orphan_content)
    
    print(f"✓ Topic map built successfully")
    print(f"   - Root topics: {len(topic_map.get_root_topics())}")
    print(f"   - Total references: {len(topic_map.references)}")
    print()
    
    # Step 6: Detect ambiguities
    print("Step 6: Detecting ambiguities...")
    ambiguity_agent = AmbiguityDetectionAgent()
    ambiguities = ambiguity_agent.analyze_topic_map(topic_map)
    
    # Add to topic map
    for amb in ambiguities:
        topic_map.add_ambiguity(amb)
    
    print(f"✓ Detected {len(ambiguities)} ambiguities:")
    
    # Show summary by severity
    severity_counts = {'high': 0, 'medium': 0, 'low': 0}
    for amb in ambiguities:
        severity_counts[amb.severity] = severity_counts.get(amb.severity, 0) + 1
    
    print(f"   - High severity: {severity_counts['high']}")
    print(f"   - Medium severity: {severity_counts['medium']}")
    print(f"   - Low severity: {severity_counts['low']}")
    print()
    
    # Step 7: AI Analysis (optional)
    print("Step 7: Running AI analysis...")
    try:
        gemini_agent = GeminiAgent(config.GEMINI_API_KEY, config.GEMINI_MODEL)
        
        # Analyze a sample of the document
        if documents:
            sample_text = documents[0].get('full_text', '')[:5000]
            ai_analysis = gemini_agent.analyze_topic_structure(sample_text, all_topics[:20])
            
            if ai_analysis['success']:
                print("✓ AI analysis completed")
            else:
                print(f"⚠ AI analysis had issues: {ai_analysis.get('analysis', 'Unknown error')}")
    except Exception as e:
        print(f"⚠ AI analysis skipped: {str(e)}")
    print()
    
    # Step 8: Generate statistics
    print("Step 8: Generating statistics...")
    stats = mapper.analyze_topic_statistics(topic_map)
    
    print("✓ Statistics generated:")
    print(f"   - Max depth: {stats['max_depth']}")
    print(f"   - Avg depth: {stats['avg_depth']:.2f}")
    print(f"   - Topics with children: {stats['topics_with_children']}")
    print(f"   - Leaf topics: {stats['leaf_topics']}")
    print()
    
    # Step 9: Generate outputs
    print("Step 9: Generating output files...")
    
    report_gen = ReportGenerator(config.OUTPUT_DIR)
    visualizer = TopicVisualizer(config.OUTPUT_DIR)
    
    # Generate JSON
    report_gen.generate_topic_map_json(topic_map)
    
    # Generate CSV
    report_gen.generate_ambiguity_report_csv(ambiguities)
    
    # Generate markdown
    report_gen.generate_navigation_agent_design(topic_map, stats)
    
    # Generate visualizations
    if len(all_topics) > 0:
        try:
            visualizer.create_cross_reference_graph(topic_map)
        except Exception as e:
            print(f"⚠ Could not create cross-reference graph: {e}")
        
        try:
            visualizer.create_hierarchy_tree(topic_map)
        except Exception as e:
            print(f"⚠ Could not create hierarchy tree: {e}")
        
        try:
            visualizer.create_statistics_chart(stats)
        except Exception as e:
            print(f"⚠ Could not create statistics chart: {e}")
    
    print()
    print("=" * 70)
    print("✅ Processing Complete!")
    print("=" * 70)
    print(f"\nOutputs saved to: {config.OUTPUT_DIR}")
    print("\nGenerated files:")
    print("  📄 topic_map.json - Complete topic hierarchy")
    print("  📊 ambiguity_report.csv - Detected issues and resolutions")
    print("  📝 navigation_agent_design.md - Architecture documentation")
    print("  📈 cross_reference_graph.pdf - Visual relationship diagram")
    print("  🌳 topic_hierarchy.pdf - Hierarchical tree view")
    print("  📊 topic_statistics.pdf - Statistical analysis")
    print()
    
    # Show key findings
    if ambiguities:
        print("⚠ Key Findings:")
        high_priority = [a for a in ambiguities if a.severity == 'high']
        if high_priority:
            print(f"\n  High Priority Issues ({len(high_priority)}):")
            for amb in high_priority[:3]:
                print(f"    • {amb.description[:80]}...")
        
        print(f"\n  See ambiguity_report.csv for complete details and resolution strategies")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
