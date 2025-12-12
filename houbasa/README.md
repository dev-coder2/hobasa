# 🗺️ Semantic Topic Mapping System

> An intelligent document navigation system powered by AI that extracts topics, builds relationship maps, and detects ambiguities in document structures.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🌟 Features

### 📑 Comprehensive Topic Extraction
- Extracts **ALL topics** from documents (not just sequential)
- Supports multiple numbering schemes:
  - Standard (1, 2, 3...)
  - Decimal (1.1, 1.2, 5.3.2...)
  - Alphabetic (5.1.a, 5.1.b...)
  - Roman numerals (I, II, III...)
- Multi-format support: PDF, DOCX, TXT

### 🔗 Intelligent Relationship Mapping
- **Parent-child hierarchies** (Topic 5 → 5.1 → 5.1.a)
- **Cross-references** (Topic 12 "See Topic 8")
- **Forward references** (Topic 3 mentions "as detailed in Topic 22")
- **Backward references** (Topic 30 modifies Topic 4)
- **Orphan content detection** (text not in any topic)

### 🤖 AI-Powered Ambiguity Detection
- Detects missing topics in sequences
- Flags inconsistent numbering
- Identifies broken references
- **Handles the "Hidden Trap"** (Topic 18.3 exists, 18.2 missing, 18 references 18.2)
- Provides resolution strategies with severity ratings

### 📊 Visual Outputs
- Network diagram of cross-references
- Hierarchical tree visualization
- Statistical analysis charts
- Comprehensive JSON/CSV/PDF reports

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

Or run the setup script:
```bash
python setup.py
```

### 2. Configure API Key
Edit `.env` file and add your Gemini API key:
```env
GEMINI_API_KEY=your_actual_api_key_here
```

Get your key from: [Google AI Studio](https://makersuite.google.com/app/apikey)

### 3. Add Documents
Place your documents in the `data/` folder:
- Sample document included for testing
- Supported formats: PDF, DOCX, TXT

### 4. Run the System
```bash
python main.py
```

Or use convenience scripts:
```bash
# Windows
run.bat

# Linux/Mac
./run.sh
```

## 📤 Outputs

All files are generated in the `output/` folder:

| File | Description |
|------|-------------|
| 📄 `topic_map.json` | Complete topic hierarchy with all relationships |
| 📊 `ambiguity_report.csv` | Detected issues with resolution strategies |
| 📝 `navigation_agent_design.md` | Complete architecture documentation |
| 📈 `cross_reference_graph.pdf` | Visual network diagram of relationships |
| 🌳 `topic_hierarchy.pdf` | Hierarchical tree visualization |
| 📊 `topic_statistics.pdf` | Statistical analysis charts |

## 📁 Project Structure

```
houbasa/
├── data/                       # Input documents
│   └── sample_document.txt     # Sample with test cases
├── output/                     # Generated outputs
├── src/
│   ├── agents/                 # AI agents
│   │   ├── ambiguity_agent.py  # Detects issues
│   │   └── gemini_agent.py     # AI analysis
│   ├── extractors/             # Document parsing
│   │   ├── document_extractor.py
│   │   └── topic_extractor.py
│   ├── mappers/                # Relationship mapping
│   │   ├── cross_reference_mapper.py
│   │   └── topic_mapper.py
│   ├── visualizers/            # Output generation
│   │   ├── graph_visualizer.py
│   │   └── report_generator.py
│   ├── config.py               # Configuration
│   └── models.py               # Data models
├── main.py                     # Main application
├── test_system.py              # Basic tests
├── setup.py                    # Setup script
└── requirements.txt            # Dependencies
```

## 💡 Example Output

```
======================================================================
Semantic Topic Mapping System
======================================================================

✓ Configuration validated
📁 Found 1 document(s) to process

Step 1: Extracting document text...
✓ Extracted 1 document(s)

Step 2: Extracting topics...
✓ Found 22 topics in sample_document.txt

Step 3: Detecting cross-references...
✓ Detected 12 cross-references
✓ Detected 16 parent-child relationships

Step 6: Detecting ambiguities...
✓ Detected 3 ambiguities:
   - High severity: 1 (broken reference)
   - Medium severity: 2 (missing topics)

======================================================================
✅ Processing Complete!
======================================================================
```

## 🎯 The "Hidden Trap" Solution

**Scenario**: Topic 18.3 exists, Topic 18.2 is missing, Topic 18 references 18.2

**How it's handled**:
1. ✅ Detects 18.2 as missing in sequence
2. ✅ Identifies broken reference (18 → 18.2)
3. ✅ Flags as HIGH severity
4. ✅ Provides multiple resolution strategies
5. ✅ Documents in ambiguity report

## 🧪 Testing

Run basic functionality tests:
```bash
python test_system.py
```

This verifies:
- Topic extraction
- Reference detection
- Ambiguity detection
- Including the "hidden trap" scenario

## 📚 Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - Detailed setup and usage guide
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture diagram
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Complete feature list
- **[NEXT_STEPS.md](NEXT_STEPS.md)** - Implementation guide
- **[COMPLETION_CHECKLIST.md](COMPLETION_CHECKLIST.md)** - Full requirements checklist

## 🔧 Requirements

- Python 3.8 or higher
- Google Gemini API key (free tier available)
- Dependencies listed in `requirements.txt`

## 🎨 Customization

### Add Custom Topic Patterns
Edit `src/config.py`:
```python
TOPIC_PATTERNS = [
    r'(?:^|\n)\s*(?:Article\s+)?(\d+)(?:\.|:|\s)',
    # Add your pattern here
]
```

### Adjust Detection Rules
Modify `src/agents/ambiguity_agent.py` to customize:
- Severity thresholds
- Detection logic  
- Resolution strategies

## 🤝 Contributing

This is a placement task project. Extensions and improvements welcome:
1. Add new document formats
2. Implement additional ambiguity types
3. Create new visualization types
4. Enhance AI analysis

## 📄 License

MIT License - See LICENSE file for details

## 🙏 Acknowledgments

Built with:
- Google Gemini AI
- NetworkX for graph algorithms
- Matplotlib for visualizations
- Pydantic for data validation

## 📞 Support

For issues:
1. Check the documentation files
2. Review the sample document
3. Run test_system.py
4. Check the generated outputs

## ✅ Status

**Task 1: Complete** ✅

All requirements implemented:
- ✅ Extract ALL topics
- ✅ Build relationship maps
- ✅ Detect ambiguities
- ✅ Handle hidden trap scenario
- ✅ Generate all deliverables

---

**Ready to map your documents!** 🚀
