# Quick Start Guide

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   
   Or run the setup script:
   ```bash
   python setup.py
   ```

2. **Configure API Key**
   
   Edit `.env` file and add your Gemini API key:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```
   
   Get your API key from: https://makersuite.google.com/app/apikey

3. **Add Documents**
   
   Place your documents in the `data/` folder:
   - Supported formats: PDF, DOCX, TXT
   - A sample document is already provided

## Running the System

```bash
python main.py
```

The system will:
1. Extract text from all documents in `data/`
2. Identify all topics and their hierarchies
3. Detect cross-references and relationships
4. Find ambiguities and inconsistencies
5. Generate comprehensive outputs in `output/`

## Output Files

After processing, you'll find these files in the `output/` folder:

### 📄 topic_map.json
Complete JSON representation of the topic hierarchy including:
- All topics with metadata
- Parent-child relationships
- Cross-references
- Orphan content

### 📊 ambiguity_report.csv
CSV file with all detected issues:
- Missing topics
- Broken references
- Inconsistent numbering
- Suggested resolutions

### 📝 navigation_agent_design.md
Comprehensive architecture documentation including:
- System design
- Component descriptions
- Edge case handling
- API specifications

### 📈 cross_reference_graph.pdf
Visual network diagram showing:
- All topics as nodes
- References as edges
- Color-coded by reference type

### 🌳 topic_hierarchy.pdf
Tree diagram showing:
- Hierarchical structure
- Parent-child relationships
- Topic organization

### 📊 topic_statistics.pdf
Statistical analysis charts:
- Topic distribution
- Reference types
- Hierarchy depth
- Most referenced topics

## Example Output

```
======================================================================
Semantic Topic Mapping System
======================================================================

✓ Configuration validated

📁 Found 1 document(s) to process:
   - sample_document.txt

Step 1: Extracting document text...
✓ Extracted 1 document(s)

Step 2: Extracting topics...
   ✓ Found 22 topics in sample_document.txt
✓ Total topics extracted: 22

Step 3: Detecting cross-references...
✓ Detected 12 cross-references
✓ Detected 16 parent-child relationships

Step 4: Identifying orphan content...
✓ Found 1 orphan content segment(s)

Step 5: Building topic map...
✓ Topic map built successfully
   - Root topics: 8
   - Total references: 28

Step 6: Detecting ambiguities...
✓ Detected 3 ambiguities:
   - High severity: 1
   - Medium severity: 2
   - Low severity: 0

======================================================================
✅ Processing Complete!
======================================================================
```

## Understanding the Hidden Trap

The sample document includes the "hidden trap" scenario:
- **Topic 6.2** references **Topic 6.2.1**
- **Topic 6.2.1** doesn't exist
- **Topic 6.3** exists, creating a sequence gap

The system detects this as a **broken reference** with **high severity** and suggests:
1. Verify if Topic 6.2.1 exists in source
2. Create placeholder for missing topic
3. Update reference if needed

## Customization

### Adding Custom Topic Patterns

Edit `src/config.py` and add patterns to `TOPIC_PATTERNS`:
```python
TOPIC_PATTERNS = [
    r'(?:^|\n)\s*(?:Section\s+)?(\d+)(?:\.|:|\s)',
    # Add your custom pattern here
]
```

### Adjusting Ambiguity Detection

Modify `src/agents/ambiguity_agent.py` to customize:
- Severity thresholds
- Detection logic
- Resolution strategies

## Troubleshooting

### API Key Issues
```
❌ Configuration error: GEMINI_API_KEY not set in .env file
```
**Solution:** Edit `.env` and add your API key

### No Topics Found
```
⚠ No topics found in documents
```
**Solution:** Check if your documents have clear topic markers (numbers, headings, etc.)

### Import Errors
```
Import "google.generativeai" could not be resolved
```
**Solution:** Run `pip install -r requirements.txt`

## Next Steps

1. Upload your actual documents to `data/`
2. Run the system
3. Review `ambiguity_report.csv` for issues
4. Examine visualizations in `output/`
5. Use `topic_map.json` for integration with other systems

## Support

For issues or questions:
- Check the `navigation_agent_design.md` for detailed architecture
- Review the source code in `src/`
- Examine the sample outputs
