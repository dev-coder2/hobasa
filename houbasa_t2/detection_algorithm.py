"""
Contradiction Detection Algorithm for Regulatory Documents
Powered by Google Gemini AI for advanced semantic analysis
"""

import google.generativeai as genai
import os
import json
import re
from typing import List, Dict, Tuple
from dataclasses import dataclass
from enum import Enum
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ContradictionType(Enum):
    """Types of contradictions that can be detected"""
    DIRECT = "Direct Contradiction"
    TEMPORAL = "Temporal Contradiction"
    SCOPE = "Scope Contradiction"
    DEFINITIONAL = "Definitional Contradiction"
    PROCEDURAL = "Procedural Contradiction"

class Severity(Enum):
    """Severity levels for contradictions"""
    CRITICAL = "Critical"
    MODERATE = "Moderate"
    MINOR = "Minor"

@dataclass
class Contradiction:
    """Data structure for storing contradiction information"""
    id: int
    type: ContradictionType
    severity: Severity
    statement1: str
    statement2: str
    location1: str
    location2: str
    description: str
    proposed_resolution: str
    confidence: float  # 0-100%
    requires_human_judgment: bool

class ContradictionDetector:
    """
    Agentic system for detecting contradictions in regulatory documents
    using Google Gemini AI for advanced semantic understanding
    """
    
    def __init__(self, document_path: str):
        """Initialize the detector with document path"""
        self.document_path = document_path
        self.document_content = self._load_document()
        self.contradictions: List[Contradiction] = []
        self.contradiction_counter = 0
        
        # Initialize Gemini AI
        genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        
    def _load_document(self) -> str:
        """Load the document content"""
        with open(self.document_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def _extract_sections(self) -> Dict[str, str]:
        """Extract sections from the document"""
        sections = {}
        # Pattern to match section headers
        pattern = r'(SECTION \d+[:\w\s-]+|APPENDIX [A-Z]+[:\w\s-]+)'
        
        parts = re.split(pattern, self.document_content)
        
        for i in range(1, len(parts), 2):
            if i + 1 < len(parts):
                section_name = parts[i].strip()
                section_content = parts[i + 1].strip()
                sections[section_name] = section_content
        
        return sections
    
    def detect_direct_contradictions(self) -> List[Contradiction]:
        """
        Detect direct contradictions: "X is required" vs "X is prohibited"
        Uses Gemini AI to understand semantic opposites
        """
        print("🔍 Detecting direct contradictions...")
        
        prompt = f"""
        Analyze the following regulatory document for DIRECT CONTRADICTIONS where:
        - One statement says something is required/mandatory/must
        - Another statement says the same thing is prohibited/forbidden/shall not
        - Or statements that directly oppose each other logically
        
        Document:
        {self.document_content}
        
        Return a JSON array of contradictions with this structure:
        [
          {{
            "statement1": "exact quote from document",
            "location1": "Section/Topic reference",
            "statement2": "exact quote from document",
            "location2": "Section/Topic reference",
            "description": "explanation of the contradiction",
            "severity": "Critical|Moderate|Minor",
            "confidence": 0-100
          }}
        ]
        
        Only return valid JSON, no additional text.
        """
        
        try:
            response = self.model.generate_content(prompt)
            contradictions_data = json.loads(response.text.strip().replace('```json', '').replace('```', ''))
            
            for data in contradictions_data:
                self.contradiction_counter += 1
                contradiction = Contradiction(
                    id=self.contradiction_counter,
                    type=ContradictionType.DIRECT,
                    severity=Severity[data['severity'].upper()],
                    statement1=data['statement1'],
                    statement2=data['statement2'],
                    location1=data['location1'],
                    location2=data['location2'],
                    description=data['description'],
                    proposed_resolution="Recommend: " + self._generate_resolution(data),
                    confidence=float(data['confidence']),
                    requires_human_judgment=data['confidence'] < 70
                )
                self.contradictions.append(contradiction)
                
        except Exception as e:
            print(f"Error detecting direct contradictions: {e}")
        
        return self.contradictions
    
    def detect_temporal_contradictions(self) -> List[Contradiction]:
        """
        Detect temporal contradictions: Effective dates conflict
        """
        print("🔍 Detecting temporal contradictions...")
        
        prompt = f"""
        Analyze the following regulatory document for TEMPORAL CONTRADICTIONS where:
        - Effective dates conflict or are logically impossible
        - Time-based requirements contradict each other
        - Deadlines or timeframes are inconsistent
        
        Document:
        {self.document_content}
        
        Return a JSON array of contradictions with this structure:
        [
          {{
            "statement1": "exact quote from document",
            "location1": "Section/Topic reference",
            "statement2": "exact quote from document",
            "location2": "Section/Topic reference",
            "description": "explanation of the temporal contradiction",
            "severity": "Critical|Moderate|Minor",
            "confidence": 0-100
          }}
        ]
        
        Only return valid JSON, no additional text.
        """
        
        try:
            response = self.model.generate_content(prompt)
            contradictions_data = json.loads(response.text.strip().replace('```json', '').replace('```', ''))
            
            for data in contradictions_data:
                self.contradiction_counter += 1
                contradiction = Contradiction(
                    id=self.contradiction_counter,
                    type=ContradictionType.TEMPORAL,
                    severity=Severity[data['severity'].upper()],
                    statement1=data['statement1'],
                    statement2=data['statement2'],
                    location1=data['location1'],
                    location2=data['location2'],
                    description=data['description'],
                    proposed_resolution="Recommend: " + self._generate_resolution(data),
                    confidence=float(data['confidence']),
                    requires_human_judgment=data['confidence'] < 70
                )
                self.contradictions.append(contradiction)
                
        except Exception as e:
            print(f"Error detecting temporal contradictions: {e}")
        
        return self.contradictions
    
    def detect_scope_contradictions(self) -> List[Contradiction]:
        """
        Detect scope contradictions: "All Students" vs "Students except Y"
        """
        print("🔍 Detecting scope contradictions...")
        
        prompt = f"""
        Analyze the following regulatory document for SCOPE CONTRADICTIONS where:
        - One statement applies to "all" of a group
        - Another statement excludes some members of that group
        - Overlapping or conflicting applicability rules
        - Exemptions that contradict general rules
        
        Document:
        {self.document_content}
        
        Return a JSON array of contradictions with this structure:
        [
          {{
            "statement1": "exact quote from document",
            "location1": "Section/Topic reference",
            "statement2": "exact quote from document",
            "location2": "Section/Topic reference",
            "description": "explanation of the scope contradiction",
            "severity": "Critical|Moderate|Minor",
            "confidence": 0-100
          }}
        ]
        
        Only return valid JSON, no additional text.
        """
        
        try:
            response = self.model.generate_content(prompt)
            contradictions_data = json.loads(response.text.strip().replace('```json', '').replace('```', ''))
            
            for data in contradictions_data:
                self.contradiction_counter += 1
                contradiction = Contradiction(
                    id=self.contradiction_counter,
                    type=ContradictionType.SCOPE,
                    severity=Severity[data['severity'].upper()],
                    statement1=data['statement1'],
                    statement2=data['statement2'],
                    location1=data['location1'],
                    location2=data['location2'],
                    description=data['description'],
                    proposed_resolution="Recommend: " + self._generate_resolution(data),
                    confidence=float(data['confidence']),
                    requires_human_judgment=data['confidence'] < 70
                )
                self.contradictions.append(contradiction)
                
        except Exception as e:
            print(f"Error detecting scope contradictions: {e}")
        
        return self.contradictions
    
    def detect_definitional_contradictions(self) -> List[Contradiction]:
        """
        Detect definitional contradictions: Same term defined differently
        """
        print("🔍 Detecting definitional contradictions...")
        
        prompt = f"""
        Analyze the following regulatory document for DEFINITIONAL CONTRADICTIONS where:
        - The same term is defined differently in different sections
        - Inconsistent use of terminology
        - Conflicting definitions or criteria
        
        Document:
        {self.document_content}
        
        Return a JSON array of contradictions with this structure:
        [
          {{
            "statement1": "exact quote from document",
            "location1": "Section/Topic reference",
            "statement2": "exact quote from document",
            "location2": "Section/Topic reference",
            "description": "explanation of the definitional contradiction",
            "severity": "Critical|Moderate|Minor",
            "confidence": 0-100
          }}
        ]
        
        Only return valid JSON, no additional text.
        """
        
        try:
            response = self.model.generate_content(prompt)
            contradictions_data = json.loads(response.text.strip().replace('```json', '').replace('```', ''))
            
            for data in contradictions_data:
                self.contradiction_counter += 1
                contradiction = Contradiction(
                    id=self.contradiction_counter,
                    type=ContradictionType.DEFINITIONAL,
                    severity=Severity[data['severity'].upper()],
                    statement1=data['statement1'],
                    statement2=data['statement2'],
                    location1=data['location1'],
                    location2=data['location2'],
                    description=data['description'],
                    proposed_resolution="Recommend: " + self._generate_resolution(data),
                    confidence=float(data['confidence']),
                    requires_human_judgment=data['confidence'] < 70
                )
                self.contradictions.append(contradiction)
                
        except Exception as e:
            print(f"Error detecting definitional contradictions: {e}")
        
        return self.contradictions
    
    def detect_procedural_contradictions(self) -> List[Contradiction]:
        """
        Detect procedural contradictions: Conflicting process requirements
        """
        print("🔍 Detecting procedural contradictions...")
        
        prompt = f"""
        Analyze the following regulatory document for PROCEDURAL CONTRADICTIONS where:
        - Different sections describe conflicting processes or procedures
        - Steps or requirements are inconsistent
        - Compliance procedures conflict
        
        Document:
        {self.document_content}
        
        Return a JSON array of contradictions with this structure:
        [
          {{
            "statement1": "exact quote from document",
            "location1": "Section/Topic reference",
            "statement2": "exact quote from document",
            "location2": "Section/Topic reference",
            "description": "explanation of the procedural contradiction",
            "severity": "Critical|Moderate|Minor",
            "confidence": 0-100
          }}
        ]
        
        Only return valid JSON, no additional text.
        """
        
        try:
            response = self.model.generate_content(prompt)
            contradictions_data = json.loads(response.text.strip().replace('```json', '').replace('```', ''))
            
            for data in contradictions_data:
                self.contradiction_counter += 1
                contradiction = Contradiction(
                    id=self.contradiction_counter,
                    type=ContradictionType.PROCEDURAL,
                    severity=Severity[data['severity'].upper()],
                    statement1=data['statement1'],
                    statement2=data['statement2'],
                    location1=data['location1'],
                    location2=data['location2'],
                    description=data['description'],
                    proposed_resolution="Recommend: " + self._generate_resolution(data),
                    confidence=float(data['confidence']),
                    requires_human_judgment=data['confidence'] < 70
                )
                self.contradictions.append(contradiction)
                
        except Exception as e:
            print(f"Error detecting procedural contradictions: {e}")
        
        return self.contradictions
    
    def _generate_resolution(self, contradiction_data: Dict) -> str:
        """Generate a proposed resolution for a contradiction"""
        prompt = f"""
        Given this contradiction:
        Statement 1: {contradiction_data['statement1']} (from {contradiction_data['location1']})
        Statement 2: {contradiction_data['statement2']} (from {contradiction_data['location2']})
        
        Provide a brief, practical resolution strategy (1-2 sentences).
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except:
            return "Requires legal interpretation and clarification from issuing authority."
    
    def run_full_detection(self) -> List[Contradiction]:
        """Run all detection methods"""
        print("🚀 Starting comprehensive contradiction detection...")
        print("=" * 60)
        
        self.detect_direct_contradictions()
        self.detect_temporal_contradictions()
        self.detect_scope_contradictions()
        self.detect_definitional_contradictions()
        self.detect_procedural_contradictions()
        
        print("=" * 60)
        print(f"✅ Detection complete! Found {len(self.contradictions)} contradictions")
        
        return self.contradictions
    
    def get_critical_contradictions(self) -> List[Contradiction]:
        """Get only critical severity contradictions"""
        return [c for c in self.contradictions if c.severity == Severity.CRITICAL]
    
    def get_unresolved_contradictions(self) -> List[Contradiction]:
        """Get contradictions requiring human judgment"""
        return [c for c in self.contradictions if c.requires_human_judgment]
    
    def export_to_json(self, output_path: str):
        """Export contradictions to JSON format"""
        data = []
        for c in self.contradictions:
            data.append({
                'id': c.id,
                'type': c.type.value,
                'severity': c.severity.value,
                'statement1': c.statement1,
                'location1': c.location1,
                'statement2': c.statement2,
                'location2': c.location2,
                'description': c.description,
                'proposed_resolution': c.proposed_resolution,
                'confidence': c.confidence,
                'requires_human_judgment': c.requires_human_judgment
            })
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"📄 Exported contradictions to {output_path}")


def main():
    """Main execution function"""
    # Initialize detector
    detector = ContradictionDetector('data/doc.txt')
    
    # Run full detection
    contradictions = detector.run_full_detection()
    
    # Export results
    detector.export_to_json('contradictions_detected.json')
    
    # Summary statistics
    print("\n📊 DETECTION SUMMARY:")
    print(f"Total contradictions: {len(contradictions)}")
    print(f"Critical: {len([c for c in contradictions if c.severity == Severity.CRITICAL])}")
    print(f"Moderate: {len([c for c in contradictions if c.severity == Severity.MODERATE])}")
    print(f"Minor: {len([c for c in contradictions if c.severity == Severity.MINOR])}")
    print(f"Requires human judgment: {len(detector.get_unresolved_contradictions())}")


if __name__ == "__main__":
    main()
