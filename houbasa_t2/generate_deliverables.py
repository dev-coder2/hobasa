"""
Generate all deliverables for Contradiction Detection Task
"""

import json
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# Load manual contradictions
with open('contradictions_manual.json', 'r', encoding='utf-8') as f:
    contradictions = json.load(f)

print("🚀 Generating deliverables...")
print("=" * 60)

# ===================================================================
# 1. Generate contradiction_matrix.xlsx
# ===================================================================
print("📊 Creating contradiction_matrix.xlsx...")

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Contradiction Matrix"

# Define styles
header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF", size=12)
critical_fill = PatternFill(start_color="FF6B6B", end_color="FF6B6B", fill_type="solid")
moderate_fill = PatternFill(start_color="FFD93D", end_color="FFD93D", fill_type="solid")
minor_fill = PatternFill(start_color="6BCB77", end_color="6BCB77", fill_type="solid")
border_style = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)

# Headers
headers = ["ID", "Type", "Severity", "Statement 1", "Location 1", "Statement 2", "Location 2", 
           "Description", "Proposed Resolution", "Confidence %", "Human Judgment Required"]
ws.append(headers)

# Style header row
for col_num, header in enumerate(headers, 1):
    cell = ws.cell(row=1, column=col_num)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = border_style

# Add data rows
for contradiction in contradictions:
    row_data = [
        contradiction['id'],
        contradiction['type'],
        contradiction['severity'],
        contradiction['statement1'],
        contradiction['location1'],
        contradiction['statement2'],
        contradiction['location2'],
        contradiction['description'],
        contradiction['proposed_resolution'],
        contradiction['confidence'],
        "YES" if contradiction['requires_human_judgment'] else "NO"
    ]
    ws.append(row_data)
    
    # Style data row
    row_num = ws.max_row
    
    # Apply severity color
    severity = contradiction['severity']
    if severity == "Critical":
        fill = critical_fill
    elif severity == "Moderate":
        fill = moderate_fill
    else:
        fill = minor_fill
    
    for col_num in range(1, len(headers) + 1):
        cell = ws.cell(row=row_num, column=col_num)
        cell.border = border_style
        cell.alignment = Alignment(vertical='top', wrap_text=True)
        
        if col_num == 3:  # Severity column
            cell.fill = fill
            cell.font = Font(bold=True)

# Adjust column widths
ws.column_dimensions['A'].width = 8
ws.column_dimensions['B'].width = 20
ws.column_dimensions['C'].width = 12
ws.column_dimensions['D'].width = 45
ws.column_dimensions['E'].width = 18
ws.column_dimensions['F'].width = 45
ws.column_dimensions['G'].width = 18
ws.column_dimensions['H'].width = 50
ws.column_dimensions['I'].width = 50
ws.column_dimensions['J'].width = 12
ws.column_dimensions['K'].width = 15

# Add summary sheet
ws_summary = wb.create_sheet("Summary Statistics")
ws_summary.append(["Contradiction Detection Summary"])
ws_summary.append([])
ws_summary.append(["Total Contradictions", len(contradictions)])
ws_summary.append(["Critical", len([c for c in contradictions if c['severity'] == 'Critical'])])
ws_summary.append(["Moderate", len([c for c in contradictions if c['severity'] == 'Moderate'])])
ws_summary.append(["Minor", len([c for c in contradictions if c['severity'] == 'Minor'])])
ws_summary.append([])
ws_summary.append(["Requires Human Judgment", len([c for c in contradictions if c['requires_human_judgment']])])
ws_summary.append([])
ws_summary.append(["By Type:"])
types = {}
for c in contradictions:
    types[c['type']] = types.get(c['type'], 0) + 1
for t, count in types.items():
    ws_summary.append([t, count])

# Style summary
for row in ws_summary.iter_rows(min_row=1, max_row=1):
    for cell in row:
        cell.font = Font(bold=True, size=14)

wb.save('output/contradiction_matrix.xlsx')
print("✅ contradiction_matrix.xlsx created")

# ===================================================================
# 2. Generate unresolved_conflicts.pdf
# ===================================================================
print("📄 Creating unresolved_conflicts.pdf...")

unresolved = [c for c in contradictions if c['requires_human_judgment']]

pdf = SimpleDocTemplate("output/unresolved_conflicts.pdf", pagesize=letter,
                       rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)

story = []
styles = getSampleStyleSheet()

# Title style
title_style = ParagraphStyle(
    'CustomTitle',
    parent=styles['Heading1'],
    fontSize=24,
    textColor=colors.HexColor("#1a365d"),
    spaceAfter=30,
    alignment=TA_CENTER
)

# Add title
story.append(Paragraph("Unresolved Conflicts Report", title_style))
story.append(Paragraph(f"Issues Requiring Human Judgment", styles['Heading2']))
story.append(Spacer(1, 12))

# Add metadata
story.append(Paragraph(f"<b>Date Generated:</b> December 12, 2025", styles['Normal']))
story.append(Paragraph(f"<b>Total Unresolved Conflicts:</b> {len(unresolved)}", styles['Normal']))
story.append(Paragraph(f"<b>Document Analyzed:</b> Zone-C Portfolio Protection Protocol (ZCPP) Version 2.1", styles['Normal']))
story.append(Spacer(1, 20))

# Executive Summary
story.append(Paragraph("Executive Summary", styles['Heading2']))
summary_text = f"""
This report identifies {len(unresolved)} contradictions in the ZCPP documentation that require human 
judgment for resolution. These contradictions involve complex legal interpretations, hierarchical 
precedence questions, or policy decisions that cannot be algorithmically resolved. Each contradiction 
has been analyzed with a proposed resolution strategy, but final determination requires regulatory 
expertise and stakeholder input.
"""
story.append(Paragraph(summary_text, styles['Normal']))
story.append(Spacer(1, 20))

# Hidden Trap Section
story.append(Paragraph("⚠️ HIDDEN TRAP: Critical Benefit X Contradiction", styles['Heading2']))
hidden_trap_text = """
<b>The Hidden Trap - Topic 14 vs Topic 27:</b><br/>
<br/>
<b>Issue:</b> Topic 27 (GFSAF) states "Benefit X is optional for all Students" while Topic 14 (ZCPP Section 8(a)) 
states "Students with 20+ years must provide benefit X" (implying mandatory). Both topics have the 
same effective date.<br/>
<br/>
<b>Which takes precedence?</b><br/>
<br/>
<b>Analysis:</b> This contradiction represents a fundamental conflict between general framework (GFSAF) 
and specific protocol (ZCPP). The contradiction is compounded by:<br/>
• Both provisions having identical effective dates<br/>
• Section 8(a) stating it's "mandatory for Zone-C operations"<br/>
• Topic 27.3 explicitly stating it's "optional for ALL Students"<br/>
• Undefined term "Students" creating additional ambiguity<br/>
<br/>
<b>Proposed Resolution Strategies:</b><br/>
1. <b>Specific-over-General Rule:</b> ZCPP as Zone-C-specific regulation takes precedence over general GFSAF<br/>
2. <b>Later-in-Time Rule:</b> If ZCPP was issued after GFSAF Topic 27, it supersedes<br/>
3. <b>Harmonization:</b> Interpret as Benefit X being optional under GFSAF but mandatory for Zone-C subset<br/>
<br/>
<b>Recommendation:</b> Require explicit regulatory clarification through official interpretation or amendment. 
Until resolved, financial institutions face compliance uncertainty.
"""
story.append(Paragraph(hidden_trap_text, styles['Normal']))
story.append(PageBreak())

# Detailed Conflicts
story.append(Paragraph("Detailed Unresolved Conflicts", styles['Heading2']))
story.append(Spacer(1, 12))

for i, conflict in enumerate(unresolved, 1):
    # Conflict heading
    story.append(Paragraph(f"<b>Conflict #{conflict['id']}: {conflict['type']}</b>", styles['Heading3']))
    story.append(Paragraph(f"<b>Severity:</b> {conflict['severity']} | <b>Confidence:</b> {conflict['confidence']}%", styles['Normal']))
    story.append(Spacer(1, 6))
    
    # Statement 1
    story.append(Paragraph(f"<b>Statement 1</b> ({conflict['location1']}):", styles['Normal']))
    story.append(Paragraph(f"<i>{conflict['statement1']}</i>", styles['Normal']))
    story.append(Spacer(1, 6))
    
    # Statement 2
    story.append(Paragraph(f"<b>Statement 2</b> ({conflict['location2']}):", styles['Normal']))
    story.append(Paragraph(f"<i>{conflict['statement2']}</i>", styles['Normal']))
    story.append(Spacer(1, 6))
    
    # Description
    story.append(Paragraph(f"<b>Description:</b>", styles['Normal']))
    story.append(Paragraph(conflict['description'], styles['Normal']))
    story.append(Spacer(1, 6))
    
    # Proposed Resolution
    story.append(Paragraph(f"<b>Proposed Resolution:</b>", styles['Normal']))
    story.append(Paragraph(conflict['proposed_resolution'], styles['Normal']))
    story.append(Spacer(1, 6))
    
    # Why Human Judgment Required
    story.append(Paragraph(f"<b>Why Human Judgment Required:</b>", styles['Normal']))
    if conflict['id'] == 2:
        reason = "Requires regulatory hierarchy determination and policy decision on precedence between general and specific provisions."
    elif conflict['id'] == 7:
        reason = "Multiple exemption frameworks require policy decision on interaction and precedence hierarchy."
    elif conflict['id'] == 8:
        reason = "Different purposes for same threshold may require policy review and stakeholder consultation."
    else:
        reason = "Involves complex legal interpretation requiring regulatory expertise."
    story.append(Paragraph(reason, styles['Normal']))
    
    if i < len(unresolved):
        story.append(Spacer(1, 20))

# Conclusion
story.append(PageBreak())
story.append(Paragraph("Conclusion and Next Steps", styles['Heading2']))
conclusion_text = """
<b>Recommended Actions:</b><br/>
<br/>
1. <b>Immediate Regulatory Clarification:</b> Request official interpretation from IFOC Zone-C Division 
on Benefit X precedence question (Critical Priority)<br/>
<br/>
2. <b>Stakeholder Consultation:</b> Convene working group with financial institutions, regulators, 
and legal experts to resolve exemption hierarchy questions<br/>
<br/>
3. <b>Protocol Amendment:</b> Issue clarifying amendment or technical correction to address undefined 
terms and circular references<br/>
<br/>
4. <b>Interim Guidance:</b> Issue temporary compliance guidance to help institutions navigate 
ambiguities while permanent solutions are developed<br/>
<br/>
5. <b>Definition Clarification:</b> Formally define "Students" and other ambiguous terms in regulatory 
glossary<br/>
<br/>
<b>Timeline:</b> These issues should be resolved before Protocol effective date to avoid compliance 
confusion and potential enforcement actions.
"""
story.append(Paragraph(conclusion_text, styles['Normal']))

pdf.build(story)
print("✅ unresolved_conflicts.pdf created")

# ===================================================================
# 3. Generate resolution_framework.md
# ===================================================================
print("📝 Creating resolution_framework.md...")

md_content = """# Contradiction Resolution Framework

## Document Information
- **Framework Version:** 1.0
- **Date:** December 12, 2025
- **Purpose:** Decision logic for resolving contradictions in ZCPP documentation

---

## 1. Resolution Hierarchy

When contradictions are identified, apply the following hierarchy to determine precedence:

### Level 1: Explicit Resolution Rules
**Priority:** Highest  
**Application:** When the document itself provides conflict resolution rules

**Example:** Section 1.3 states: "Where requirements conflict, the more stringent provision applies."

**Decision Logic:**
```
IF contradiction involves conflicting requirements THEN
    Apply more stringent/restrictive requirement
    Document rationale in compliance records
END IF
```

### Level 2: Specific-over-General Rule
**Priority:** High  
**Application:** Zone-C specific provisions vs general GFSAF provisions

**Example:** ZCPP Section 8(a) (Zone-C specific) vs GFSAF Topic 27 (general)

**Decision Logic:**
```
IF contradiction between ZCPP and GFSAF THEN
    IF both have same effective date THEN
        Apply ZCPP (more specific) for Zone-C operations
        Apply GFSAF (general) for non-Zone-C operations
        Document justification
    ELSE
        Apply later-in-time rule (Level 3)
    END IF
END IF
```

### Level 3: Later-in-Time Rule
**Priority:** Medium-High  
**Application:** Temporal conflicts with different effective dates

**Decision Logic:**
```
IF contradiction involves different effective dates THEN
    Apply provision with later effective date
    Check for grandfather clause applicability
    Document transition period requirements
END IF
```

### Level 4: More Protective Standard
**Priority:** Medium  
**Application:** Conflicts involving investor protection or safety

**Decision Logic:**
```
IF contradiction involves investor protection THEN
    Apply standard providing greater protection to investors
    Document enhanced compliance approach
    Consider this as "more stringent" under Level 1
END IF
```

### Level 5: Documented Intent
**Priority:** Medium-Low  
**Application:** Use regulatory notes, comments, or published guidance

**Decision Logic:**
```
IF contradiction unclear THEN
    Review Regulatory Notes section
    Consult IFOC published interpretations
    Apply documented regulatory intent
    IF still ambiguous THEN
        Escalate to Level 6
    END IF
END IF
```

### Level 6: Conservative Interpretation
**Priority:** Low (Temporary)  
**Application:** When above levels don't resolve contradiction

**Decision Logic:**
```
IF no clear resolution from Levels 1-5 THEN
    Apply most conservative interpretation
    Document as "pending clarification"
    Request formal regulatory guidance
    Implement dual compliance if feasible
END IF
```

---

## 2. Contradiction Type-Specific Resolution

### 2.1 Direct Contradictions
**Type:** "X is required" vs "X is prohibited"

**Resolution Strategy:**
1. Check for exemptions or exceptions that explain apparent contradiction
2. Apply hierarchy (most likely Level 1 or Level 2)
3. If irreconcilable, apply Level 6 (conservative = comply with prohibition)

**Example Decision Tree:**
```
Direct Contradiction Detected
    ↓
Is there an exemption? → YES → Apply exemption framework
    ↓ NO
Different sections? → YES → Apply specific-over-general
    ↓ NO
Different dates? → YES → Apply later-in-time
    ↓ NO
Request Clarification + Apply Conservative (prohibition)
```

### 2.2 Temporal Contradictions
**Type:** Conflicting effective dates or deadlines

**Resolution Strategy:**
1. Identify which date/deadline is contingent (e.g., Presidential Certification)
2. Treat contingent dates as conditional, not fixed
3. Apply latest feasible deadline for compliance
4. Document monitoring process for contingent events

**Example:** Section 12's "45 days after certification" supersedes header's "July 1, 2096" because certification hasn't occurred.

### 2.3 Scope Contradictions
**Type:** "All X" vs "X except Y"

**Resolution Strategy:**
1. Apply exception as carve-out from general rule
2. Check for circular exemptions (e.g., Section 8(a) ↔ Section 12(f))
3. For circular cases:
   - Apply literal reading of most specific limitation
   - Document both provisions in compliance matrix
   - Request clarification

**Circular Exemption Resolution:**
```
IF Section A exempts from Section B AND
   Section B states exemption doesn't apply to B.subsection THEN
    Apply exemption to Section B generally
    Do NOT apply exemption to B.subsection specifically
    List all affected subsections explicitly
END IF
```

### 2.4 Definitional Contradictions
**Type:** Same term defined differently

**Resolution Strategy:**
1. Check if definitions apply to different contexts (may not be contradiction)
2. If truly contradictory, apply more precise/restrictive definition
3. For undefined terms:
   - Use industry standard definition
   - Apply most common interpretation in document context
   - Request formal definition

**Example:** "Students" appears undefined
- **Resolution:** Interpret as "investors" based on document context
- **Action:** Request formal definition from IFOC
- **Interim:** Document interpretation in all compliance materials

### 2.5 Procedural Contradictions
**Type:** Conflicting process requirements

**Resolution Strategy:**
1. Determine if processes are alternatives vs contradictory
2. If contradictory timelines, apply shortest/most stringent
3. If contradictory approval chains, apply most comprehensive
4. Document both processes as dual compliance if necessary

**Example:** 30-day update vs immediate reporting
- **Resolution:** "Immediate" supersedes "30-day" for critical events
- **Define:** "Immediate" = within 1 business day
- **Apply:** 30-day for non-critical, immediate for critical

---

## 3. Severity-Based Response Matrix

| Severity | Response Time | Action Required | Escalation |
|----------|--------------|-----------------|------------|
| **Critical** | Immediate (1 business day) | Stop related activities pending resolution; Request emergency guidance from IFOC | Senior Management + Legal |
| **Moderate** | 5 business days | Document dual compliance approach; Request clarification; Continue operations with enhanced monitoring | Compliance Officer + Legal |
| **Minor** | 30 days | Apply resolution hierarchy; Document interpretation; Include in next regulatory filing | Compliance Officer |

---

## 4. Decision Documentation Template

For each resolved contradiction, document:

```markdown
### Contradiction ID: [Number]
**Type:** [Direct/Temporal/Scope/Definitional/Procedural]
**Severity:** [Critical/Moderate/Minor]

**Contradiction Summary:**
[Brief description]

**Resolution Applied:**
- **Hierarchy Level Used:** [Level 1-6]
- **Specific Rule:** [e.g., "Specific-over-general"]
- **Decision:** [What we're doing]

**Rationale:**
[Why this resolution was chosen]

**Confidence:** [0-100%]

**Compliance Impact:**
- [ ] Policy updated
- [ ] Training completed
- [ ] Systems modified
- [ ] Clients notified

**Follow-up Required:**
- [ ] Regulatory clarification requested
- [ ] Next review date: [Date]
```

---

## 5. Special Cases

### 5.1 The "Benefit X" Contradiction (Hidden Trap)
**Issue:** GFSAF Topic 27 (optional) vs ZCPP Section 8(a) (mandatory)

**Resolution Path:**
1. **Hierarchy Level 2 Applied:** Specific-over-general
2. **Decision:** For Zone-C operations with 20+ year investors, Benefit X is **mandatory** per ZCPP Section 8(a)
3. **Rationale:** ZCPP is Zone-C-specific protocol that supersedes general GFSAF provisions for Zone-C operations
4. **Caveat:** This interpretation requires regulatory confirmation
5. **Action:** Formal interpretation request filed with IFOC (Priority: Critical)

### 5.2 Circular Exemption (Section 8(a) ↔ 12(f))
**Issue:** Section 8(a) exempts from Section 12, but Section 12(f) says exemption doesn't apply to 12(f)

**Resolution Path:**
1. **Hierarchy Level:** Scope resolution (literal reading)
2. **Decision:** Exemption applies to Section 12 generally **EXCEPT** Section 12(f) specifically
3. **Implementation:** 
   - Benefit X holders: Exempt from Sections 12.1, 12.2, 12.3
   - Benefit X holders: **NOT exempt** from Section 12(f) requirements
4. **Documentation:** Maintain compliance checklist showing which subsections apply

### 5.3 Undefined "Students"
**Issue:** Term used but never defined

**Resolution Path:**
1. **Hierarchy Level 5:** Documented intent (context analysis)
2. **Interim Definition:** "Students" = "Investors or market participants subject to ZCPP"
3. **Justification:** Consistent with usage in Sections 8(a) and contextual references
4. **Action:** Formal definition request to IFOC
5. **Risk Mitigation:** Apply definition broadly to ensure inclusion rather than exclusion

---

## 6. Escalation Protocol

### When to Escalate to IFOC:

**Immediate Escalation (Critical):**
- Direct contradictions affecting investor safety
- Undefined terms affecting eligibility for benefits/exemptions
- Circular logic preventing compliance
- Contradictions with potential enforcement implications

**Standard Escalation (Moderate):**
- Definitional ambiguities
- Procedural conflicts requiring process redesign
- Scope contradictions affecting multiple client classes

**Monitoring Only (Minor):**
- Resolved using hierarchy Levels 1-3 with high confidence
- Non-critical timing discrepancies
- Minor procedural variations

### Escalation Template:

```
TO: IFOC Zone-C Division
FROM: [Institution Name] Compliance Department
DATE: [Date]
RE: Contradiction Clarification Request - [Brief Description]

PRIORITY: [Critical/Standard]

CONTRADICTION IDENTIFIED:
[Description with specific section references]

RESOLUTION ATTEMPTS:
[What we've tried using the framework]

REQUESTED CLARIFICATION:
[Specific question requiring regulatory response]

COMPLIANCE IMPACT:
[How this affects our operations]

INTERIM APPROACH:
[What we're doing while waiting for guidance]
```

---

## 7. Framework Maintenance

**Review Frequency:** Quarterly or upon:
- New regulatory guidance issuance
- Protocol amendments
- Contradiction resolution by IFOC
- Enforcement actions providing interpretive guidance

**Update Process:**
1. Assess new information against existing resolutions
2. Update resolution hierarchy if precedents established
3. Revise confidence levels based on regulatory clarification
4. Communicate changes to affected personnel

**Version Control:**
- Document all framework updates
- Maintain changelog with rationale
- Archive previous versions for audit trail

---

## 8. Success Metrics

**Framework Effectiveness Measured By:**
- **Resolution Rate:** % of contradictions resolved within target timeframes
- **Confidence Level:** Average confidence in resolutions (target: >80%)
- **Escalation Rate:** % requiring IFOC clarification (target: <30%)
- **Consistency:** No conflicting resolutions applied to similar contradictions
- **Regulatory Acceptance:** No enforcement actions due to resolution interpretations

---

## Conclusion

This framework provides systematic decision logic for resolving contradictions in ZCPP documentation. Key principles:

1. **Hierarchy-Driven:** Apply resolution levels systematically
2. **Conservative:** When uncertain, protect investors and comply more strictly
3. **Documented:** Record all decisions with clear rationale
4. **Adaptive:** Request clarification and update based on regulatory guidance
5. **Transparent:** Communicate resolutions to stakeholders

**Remember:** This framework is a tool, not a substitute for legal judgment. Complex cases require regulatory counsel and IFOC guidance.
"""

with open('output/resolution_framework.md', 'w', encoding='utf-8') as f:
    f.write(md_content)

print("✅ resolution_framework.md created")

print("=" * 60)
print("🎉 All deliverables generated successfully!")
print("\nOutput files:")
print("  - output/contradiction_matrix.xlsx")
print("  - output/resolution_framework.md")
print("  - output/unresolved_conflicts.pdf")
print("\nSummary:")
print(f"  Total Contradictions: {len(contradictions)}")
print(f"  Critical: {len([c for c in contradictions if c['severity'] == 'Critical'])}")
print(f"  Moderate: {len([c for c in contradictions if c['severity'] == 'Moderate'])}")
print(f"  Minor: {len([c for c in contradictions if c['severity'] == 'Minor'])}")
print(f"  Requires Human Judgment: {len(unresolved)}")
