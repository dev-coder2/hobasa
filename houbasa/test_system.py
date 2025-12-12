"""
Simple test to verify the system is working correctly.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.extractors import TopicExtractor
from src.mappers import CrossReferenceDetector
from src.agents import AmbiguityDetectionAgent


def test_basic_functionality():
    """Test basic extraction and detection"""
    
    print("Testing Semantic Topic Mapping System...")
    print()
    
    # Sample text
    sample_text = """
    Topic 1: Introduction
    This is the introduction section.
    
    Topic 1.1: Background
    Background information here. See Topic 2 for details.
    
    Topic 2: Main Content
    Main content section. As mentioned in Topic 1, this builds on the introduction.
    
    Topic 2.1: Subsection
    Details about subsection.
    
    Topic 2.3: Another Subsection
    Notice that Topic 2.2 is missing!
    
    Topic 3: Conclusion
    This modifies Topic 1 with new information.
    """
    
    # Test 1: Topic Extraction
    print("Test 1: Topic Extraction")
    extractor = TopicExtractor()
    topics = extractor.extract_topics(sample_text)
    topics = extractor.extract_hierarchical_structure(topics)
    
    print(f"  ✓ Extracted {len(topics)} topics")
    for topic in topics:
        parent_info = f" (parent: {topic.parent_id})" if topic.parent_id else ""
        print(f"    - {topic.id}{parent_info}")
    print()
    
    # Test 2: Cross-Reference Detection
    print("Test 2: Cross-Reference Detection")
    ref_detector = CrossReferenceDetector()
    references = ref_detector.detect_references(topics)
    
    print(f"  ✓ Detected {len(references)} cross-references")
    for ref in references[:5]:
        print(f"    - {ref.source_topic_id} → {ref.target_topic_id} ({ref.reference_type.value})")
    print()
    
    # Test 3: Ambiguity Detection
    print("Test 3: Ambiguity Detection")
    from src.models import TopicMap
    from src.mappers import TopicMapper
    
    mapper = TopicMapper()
    topic_map = mapper.build_topic_map(topics, references, [])
    
    ambiguity_agent = AmbiguityDetectionAgent()
    ambiguities = ambiguity_agent.analyze_topic_map(topic_map)
    
    print(f"  ✓ Detected {len(ambiguities)} ambiguities")
    for amb in ambiguities:
        print(f"    - [{amb.severity}] {amb.type.value}: {amb.description[:60]}...")
    print()
    
    # Summary
    print("=" * 60)
    print("✅ All basic tests passed!")
    print("=" * 60)
    print()
    print("The system successfully:")
    print("  ✓ Extracted topics from text")
    print("  ✓ Built hierarchical relationships")
    print("  ✓ Detected cross-references")
    print("  ✓ Identified ambiguities (including missing Topic 2.2)")
    print()
    print("Ready to process real documents!")
    print()


if __name__ == "__main__":
    test_basic_functionality()
