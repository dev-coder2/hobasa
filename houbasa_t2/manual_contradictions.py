"""
Manual Contradiction Analysis - Extracted from Document Review
This provides the identified contradictions while AI processing completes
"""

import json

# Key contradictions identified from document analysis
contradictions = [
    {
        "id": 1,
        "type": "Scope Contradiction",
        "severity": "Critical",
        "statement1": "Section 8(a): Students with 20+ years of investing experience in Zone-C markets are entitled to Benefit X... includes: d. Exemption from certain restrictions in Section 12",
        "location1": "Section 8(a)",
        "statement2": "Section 12(f): Notwithstanding the Benefit X exemption provisions in Section 8(a), the exemption does NOT apply to subsection 12(f) requirements",
        "location2": "Section 12(f)",
        "description": "Circular exemption logic: Section 8(a) grants exemption from Section 12, but Section 12(f) explicitly states that Section 8(a) exemption does not apply to Section 12(f). This creates a self-referential contradiction.",
        "proposed_resolution": "Recommend: Clarify that Section 8(a) exemption applies to Section 12 generally but NOT to Section 12(f) specifically. The Protocol should state which subsections of Section 12 are covered by the exemption.",
        "confidence": 95,
        "requires_human_judgment": False
    },
    {
        "id": 2,
        "type": "Direct Contradiction",
        "severity": "Critical",
        "statement1": "Section 8(a): Note: Per GFSAF Topic 27, Benefit X is optional for all Students in general markets, but mandatory for Zone-C operations.",
        "location1": "Section 8(a) / GFSAF Topic 27",
        "statement2": "Regulatory Notes #3: GFSAF Topic 27.3 states 'Benefit X is optional for all Students.' However, Section 8(a) of this Protocol indicates Benefit X is available (and arguably mandatory) for Zone-C operations with 20+ years experience.",
        "location2": "GFSAF Topic 27.3 vs Section 8(a)",
        "description": "Hidden Trap: Topic 27 says Benefit X is optional for ALL Students, but Section 8(a) says it's mandatory for Zone-C operations. Both have the same effective date. This is the specific contradiction mentioned in the task requirements.",
        "proposed_resolution": "Recommend: Apply specific-over-general rule: ZCPP Section 8(a) as Zone-C-specific regulation should take precedence over general GFSAF Topic 27 for Zone-C operations. However, this requires explicit hierarchical clarification.",
        "confidence": 85,
        "requires_human_judgment": True
    },
    {
        "id": 3,
        "type": "Definitional Contradiction",
        "severity": "Moderate",
        "statement1": "Section 2.2(d): A 'Zone-C Client' maintains substantial operations in Zone-C per Section 8",
        "location1": "Section 2.2(d)",
        "statement2": "Appendix B: 'Substantial Operations in Zone-C': Maintaining: * Physical office presence in Zone-C, OR * 5+ employees dedicated to Zone-C operations, OR * 30%+ of revenue from Zone-C clients, OR * Regular (weekly) trading activity in Zone-C markets",
        "location2": "Appendix B",
        "description": "Circular definition: Section 2.2 refers to Section 8 for 'substantial operations,' but Section 8 doesn't define it. Appendix B provides definition using the term 'substantial' within the definition itself ('Substantial Asset Holdings'), creating circularity.",
        "proposed_resolution": "Recommend: Revise Appendix B to provide concrete, non-circular thresholds without using 'substantial' in the definition of 'Substantial Operations.'",
        "confidence": 90,
        "requires_human_judgment": False
    },
    {
        "id": 4,
        "type": "Definitional Contradiction",
        "severity": "Critical",
        "statement1": "Section 8(a): 'Students with 20+ years of investing experience...'",
        "location1": "Section 8(a)",
        "statement2": "Regulatory Notes #4: The term 'Students' appears in Section 8(a) and GFSAF Topic 27 but is never formally defined. Context suggests it may mean 'investors,' 'clients,' or 'market participants,' but this ambiguity creates interpretive challenges.",
        "location2": "Throughout document",
        "description": "Undefined key term: 'Students' is used as a critical category for Benefit X eligibility but never defined. Makes it impossible to determine who qualifies.",
        "proposed_resolution": "Recommend: Add formal definition of 'Students' in Section 2 or Appendix B. Likely intended to mean 'investors' or 'qualified investors' based on context.",
        "confidence": 95,
        "requires_human_judgment": False
    },
    {
        "id": 5,
        "type": "Temporal Contradiction",
        "severity": "Critical",
        "statement1": "Document Header: Effective: July 1, 2096 (45 days after Presidential Certification per Proclamation 2096-012)",
        "location1": "Header / Section 1",
        "statement2": "Section 12.1: This Protocol's effectiveness is contingent upon Presidential Certification per Proclamation 2096-012. If certification not issued, Protocol remains in pending status... Regulatory Notes #1: As of publication date, Presidential Certification has NOT been issued. Therefore, the Protocol is currently in 'pending' status with no determinable effective date.",
        "location2": "Section 12.1 / Regulatory Notes",
        "description": "The document states a specific effective date (July 1, 2096) in the header, but Section 12 makes this contingent on Presidential Certification which has not occurred. The effective date is therefore both stated and uncertain.",
        "proposed_resolution": "Recommend: Header should state 'Effective: 45 days after Presidential Certification (Target: July 1, 2096)' to indicate conditional nature. Alternatively, issue amendment once certification obtained.",
        "confidence": 92,
        "requires_human_judgment": False
    },
    {
        "id": 6,
        "type": "Procedural Contradiction",
        "severity": "Moderate",
        "statement1": "Section 11.3(a): Zone-C records must be retained: Minimum 10 years (vs 7 years under GFSAF Topic 20)",
        "location1": "Section 11.3(a)",
        "statement2": "Section 1.3: This Protocol supplements and does not replace requirements under GFSAF. Where requirements conflict, the more stringent provision applies.",
        "location2": "Section 1.3",
        "description": "While Section 1.3 provides conflict resolution (more stringent applies), creating different retention periods for Zone-C vs general operations may create operational confusion and records management contradictions.",
        "proposed_resolution": "Recommend: Not a true contradiction due to Section 1.3's resolution rule (10 years is more stringent). However, clarify in operational guidance that 10-year retention applies to Zone-C records specifically.",
        "confidence": 75,
        "requires_human_judgment": False
    },
    {
        "id": 7,
        "type": "Scope Contradiction",
        "severity": "Moderate",
        "statement1": "Section 2.3: Note that Section 8(a) exempts certain investors from Section 12 requirements, but Section 12(f) states that Section 8(a) exemption doesn't apply to subsection 12(f)",
        "location1": "Section 2.3",
        "statement2": "Section 7.1: Small Investor Exemption - Investors with Zone-C assets below $100,000 may be exempt from: a. Enhanced disclosure requirements of Section 4.1...",
        "location2": "Section 7",
        "description": "Multiple exemption frameworks exist (Section 2.3 references 8(a) exemption, Section 7 provides separate exemptions). Unclear how exemptions interact or which takes precedence.",
        "proposed_resolution": "Recommend: Create exemption hierarchy matrix showing relationship between Section 7 exemptions, Section 8(a) exemptions, and their limitations. Clarify cumulative vs mutually exclusive nature.",
        "confidence": 80,
        "requires_human_judgment": True
    },
    {
        "id": 8,
        "type": "Scope Contradiction",
        "severity": "Minor",
        "statement1": "Section 2.1(c): Financial Institutions with 20+ years of operation serving Zone-C markets [are covered entities]",
        "location1": "Section 2.1(c)",
        "statement2": "Section 8(a): Students with 20+ years of investing experience in Zone-C markets are entitled to Benefit X",
        "location2": "Section 8(a)",
        "description": "20-year threshold used for both: (1) determining which institutions are covered by Protocol, and (2) determining investor eligibility for Benefit X. Different purposes may warrant different thresholds.",
        "proposed_resolution": "Recommend: Review whether 20-year threshold is appropriate for both institutional coverage and individual investor benefits, or if these should be differentiated.",
        "confidence": 65,
        "requires_human_judgment": True
    },
    {
        "id": 9,
        "type": "Definitional Contradiction",
        "severity": "Moderate",
        "statement1": "Appendix B: 'Substantial Asset Holdings in Zone-C': Asset holdings in Zone-C exceeding $500,000 OR representing more than 30% of investor's total portfolio",
        "location1": "Appendix B",
        "statement2": "Section 2.2(b): A 'Zone-C Client' means any investor who: Holds assets located in Zone-C exceeding $500,000",
        "location2": "Section 2.2(b)",
        "description": "Inconsistent definition: Section 2.2(b) uses only $500,000 threshold for Zone-C Client, while Appendix B's 'Substantial Asset Holdings' definition includes OR condition of 30% of portfolio. Unclear if these are meant to be the same or different concepts.",
        "proposed_resolution": "Recommend: Clarify whether 'Zone-C Client' and 'Substantial Asset Holdings in Zone-C' are synonymous. If different, explain the distinction. If same, align definitions exactly.",
        "confidence": 88,
        "requires_human_judgment": False
    },
    {
        "id": 10,
        "type": "Procedural Contradiction",
        "severity": "Minor",
        "statement1": "Section 3.2(d): Update registrations within 30 days of material changes",
        "location1": "Section 3.2(d)",
        "statement2": "Section 9.3 Event Reporting: Immediate reporting required for: a. Loss of Zone-C Advisor status b. Regulatory actions by Zone-C authorities...",
        "location2": "Section 9.3",
        "description": "Timeline contradiction: Section 3.2(d) allows 30 days to update registration for material changes, but Section 9.3 requires immediate reporting for certain events which could be material changes (e.g., loss of advisor status).",
        "proposed_resolution": "Recommend: Clarify that Section 9.3 'immediate' reporting requirements supersede the 30-day general update requirement for specified critical events. Define 'immediate' (e.g., within 1 business day).",
        "confidence": 85,
        "requires_human_judgment": False
    },
    {
        "id": 11,
        "type": "Direct Contradiction",
        "severity": "Minor",
        "statement1": "Section 13.2(a): Zone-C Clients must receive: Monthly statements (vs quarterly under GFSAF Topic 11)",
        "location1": "Section 13.2(a)",
        "statement2": "Section 9.1: Quarterly Zone-C Reports - Financial Institutions must file Form ZC-Q within 30 days of quarter end",
        "location2": "Section 9.1",
        "description": "Frequency mismatch: Clients receive monthly statements but institutions file quarterly reports. While not a direct contradiction, could create gaps in reporting alignment.",
        "proposed_resolution": "Recommend: Not a true contradiction (different audiences/purposes). However, clarify that monthly client statements aggregate into quarterly institutional reports. Consider requiring monthly institutional reports for consistency.",
        "confidence": 70,
        "requires_human_judgment": False
    },
    {
        "id": 12,
        "type": "Scope Contradiction",
        "severity": "Moderate",
        "statement1": "Section 6.2: Zone-C Advisors shall not: Execute transactions violating Section 10 concentration limits",
        "location1": "Section 6.2(d)",
        "statement2": "Section 10.1(c): 75% for institutional investors with exemption; Section 10.2(c): 25% for institutional investors with exemption",
        "location2": "Section 10",
        "description": "Absolute prohibition in Section 6.2 conflicts with exemption framework in Section 10 which allows higher limits for institutional investors with proper exemptions.",
        "proposed_resolution": "Recommend: Revise Section 6.2(d) to read: 'Execute transactions violating Section 10 concentration limits unless exemption granted per Section 7 or Section 10.'",
        "confidence": 82,
        "requires_human_judgment": False
    }
]

# Save to JSON
with open('contradictions_manual.json', 'w', encoding='utf-8') as f:
    json.dump(contradictions, f, indent=2, ensure_ascii=False)

print(f"✅ Manually identified {len(contradictions)} contradictions")
print("\n📊 BREAKDOWN:")
print(f"Critical: {len([c for c in contradictions if c['severity'] == 'Critical'])}")
print(f"Moderate: {len([c for c in contradictions if c['severity'] == 'Moderate'])}")
print(f"Minor: {len([c for c in contradictions if c['severity'] == 'Minor'])}")
print(f"\nRequires human judgment: {len([c for c in contradictions if c['requires_human_judgment']])}")
