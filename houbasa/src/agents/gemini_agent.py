"""
Gemini AI agent for intelligent document analysis.
"""
import os
import google.generativeai as genai
from typing import List, Dict, Optional
from ..models import Topic, TopicMap, Ambiguity


class GeminiAgent:
    """AI-powered agent using Google Gemini for intelligent analysis"""
    
    def __init__(self, api_key: str, model_name: str = "gemini-1.5-pro-latest"):
        """Initialize Gemini agent"""
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)
        self.chat = None
    
    def analyze_topic_structure(self, text: str, topics: List[Topic]) -> Dict:
        """
        Use Gemini to analyze topic structure and suggest improvements.
        
        Args:
            text: Full document text
            topics: Extracted topics
            
        Returns:
            Analysis results with suggestions
        """
        prompt = f"""
You are analyzing a document with {len(topics)} topics. 

Document excerpt (first 2000 chars):
{text[:2000]}

Extracted topics:
{self._format_topics_for_prompt(topics[:20])}

Please analyze:
1. Are there any topics that might have been missed?
2. Are the topic boundaries correctly identified?
3. Are there any numbering inconsistencies?
4. Suggest any improvements to the topic extraction.

Provide your analysis in a structured format.
"""
        
        try:
            response = self.model.generate_content(prompt)
            return {
                "analysis": response.text,
                "success": True
            }
        except Exception as e:
            return {
                "analysis": f"Error: {str(e)}",
                "success": False
            }
    
    def suggest_missing_topics(self, topic_map: TopicMap, context: str) -> List[str]:
        """
        Use Gemini to suggest potentially missing topics.
        
        Args:
            topic_map: Current topic map
            context: Document context
            
        Returns:
            List of suggested topic IDs that might be missing
        """
        existing_ids = sorted(topic_map.topics.keys())
        
        prompt = f"""
Analyze this sequence of topic IDs for missing entries:
{existing_ids}

Context from document:
{context[:1000]}

Identify any topic IDs that appear to be missing based on:
1. Sequential numbering (e.g., 1, 2, 4, 5 - missing 3)
2. Hierarchical structure (e.g., 5.1, 5.3 - missing 5.2)
3. References to non-existent topics

List only the missing topic IDs, one per line.
"""
        
        try:
            response = self.model.generate_content(prompt)
            suggested = [line.strip() for line in response.text.split('\n') if line.strip()]
            return suggested
        except Exception as e:
            print(f"Gemini error: {e}")
            return []
    
    def resolve_ambiguity(self, ambiguity: Ambiguity, context: str) -> str:
        """
        Use Gemini to suggest resolution for specific ambiguity.
        
        Args:
            ambiguity: Ambiguity to resolve
            context: Relevant document context
            
        Returns:
            Suggested resolution
        """
        prompt = f"""
Ambiguity detected:
Type: {ambiguity.type.value}
Description: {ambiguity.description}
Affected topics: {ambiguity.affected_topics}
Current suggestion: {ambiguity.suggested_resolution}

Context:
{context[:1500]}

Provide a detailed resolution strategy for this ambiguity. Be specific and actionable.
"""
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Could not generate AI resolution: {str(e)}"
    
    def analyze_cross_references(self, topic_map: TopicMap) -> Dict:
        """
        Analyze cross-reference patterns using AI.
        
        Args:
            topic_map: Complete topic map
            
        Returns:
            Analysis of reference patterns
        """
        ref_summary = []
        for ref in topic_map.references[:50]:  # Limit for prompt size
            ref_summary.append(f"{ref.source_topic_id} → {ref.target_topic_id} ({ref.reference_type.value})")
        
        prompt = f"""
Analyze these topic cross-references:

{chr(10).join(ref_summary)}

Identify:
1. Unusual reference patterns
2. Circular references
3. Topics that are heavily referenced
4. Isolated topic clusters
5. Potential structural issues

Provide insights about the document's reference structure.
"""
        
        try:
            response = self.model.generate_content(prompt)
            return {
                "insights": response.text,
                "success": True
            }
        except Exception as e:
            return {
                "insights": f"Error: {str(e)}",
                "success": False
            }
    
    def _format_topics_for_prompt(self, topics: List[Topic]) -> str:
        """Format topics for inclusion in prompt"""
        formatted = []
        for topic in topics:
            title = topic.title[:50] if topic.title else "No title"
            content_preview = topic.content[:100] if topic.content else "No content"
            formatted.append(f"- {topic.id}: {title} | {content_preview}...")
        
        return "\n".join(formatted)
