# Session Notes - December 2, 2024

## What Was Added Today

### Author Map Feature (Hierarchical Retrieval System)

Added a complete two-tier retrieval architecture to enable efficient "author expert" summoning.

#### New Files Created

1. **AUTHOR-MAP-SCHEMA.md**
   - Complete schema for chapter/section-level summaries
   - Hierarchical structure: work → book → chapter → section
   - Integration with ChromaDB (separate collection)
   - Query patterns for hierarchical retrieval

2. **generate-author-map.py**
   - Python script to generate author maps from source texts
   - Parses markdown structure automatically
   - Uses Claude to generate summaries for each level
   - Extracts key concepts, topics, and terms
   - Creates embeddings and stores in ChromaDB

3. **author-map-example.jsonl**
   - Example output showing the complete structure
   - Augustine's Confessions: work → Book XI → Chapter 14 → Section 17
   - Demonstrates summary format and metadata

#### Updated Files

1. **QUERY-PATTERNS.md**
   - Added 8 new query patterns (13-20)
   - Pattern 13: Two-tier hierarchical retrieval
   - Pattern 14: Cross-author chapter discovery
   - Pattern 15: Quick author overview
   - Pattern 16: Concept-focused chapter search
   - Pattern 17: Navigate document structure
   - Pattern 18: Find author's treatment of a term
   - Pattern 19: Comparative chapter analysis
   - Pattern 20: Efficient "author expert" summoning (key feature!)
   - Added complete integration examples

2. **IMPLEMENTATION-SUMMARY.md**
   - Added "Two-Tier Retrieval System" section
   - Updated workflow (added Step 3: Generate Author Map)
   - Added "Hierarchical Retrieval" to advantages
   - Updated folder structure diagram
   - Updated "Files Ready to Use" section
   - Added hierarchical retrieval to Key Principles

3. **GETTING-STARTED.md**
   - Added "Vector Search Integration" section
   - Instructions for generating author maps and embeddings
   - References to schema and query pattern documentation

4. **README.md**
   - Added "Manual + automated" and "Hierarchical retrieval" to Core Principles
   - Updated project structure to show embeddings folder and author-map.jsonl
   - Added "Vector Search (Meeting of Minds)" section with examples
   - Explained two-tier retrieval system

## How It Works

### Tier 1: Author Maps (Coarse-Grained)
- Chapter/section-level summaries with embeddings
- Fast overview of author's coverage
- Efficient filtering: "Which chapters discuss X?"
- Stored in: `authors/{author}/author-map.jsonl` + ChromaDB collection

### Tier 2: Chunk Embeddings (Fine-Grained)
- 300-500 word chunks with rich discourse analysis
- Precise passage retrieval
- 161-element discourse framework
- Stored in: ChromaDB collection with full metadata

### Combined Workflow
```python
# Step 1: Find relevant chapters (fast)
chapters = query_author_map("augustine", "What is time?")
# Returns: "Confessions Book XI", "City of God Book XI"

# Step 2: Get passages from those chapters (focused)
passages = query_chunks("What is time?", scope=chapters)
# Returns: Specific passages with discourse elements
```

## Why This Matters

**Efficiency:** Instead of searching 10,000 chunks, search ~50 chapters first, then ~200 relevant chunks

**Context:** Know which chapters discuss a topic before diving into details

**"Author Expert" Summoning:** Quickly determine if an author should be "at the table" for a discussion:
```python
should_summon_author("aquinas", "divine simplicity")
# Returns: True/False + relevant chapters + relevance score
```

## Next Steps

When you're ready to start processing authors:

1. **Prepare source text** in markdown format
2. **Generate author map:**
   ```bash
   python _master/templates/generate-author-map.py --author augustine --work confessions
   ```
3. **Generate chunk embeddings:**
   ```bash
   python _master/templates/embed-source-example.py --author augustine --work confessions
   ```
4. **Query and explore** using patterns in QUERY-PATTERNS.md

## Key Documentation

- `AUTHOR-MAP-SCHEMA.md` - Complete hierarchical retrieval documentation
- `MERGED-METADATA-SCHEMA.md` - Chunk embedding schema
- `QUERY-PATTERNS.md` - 20 practical query patterns
- `IMPLEMENTATION-SUMMARY.md` - Complete system overview
- `GETTING-STARTED.md` - Step-by-step workflow

## Status

**System:** Fully designed and documented
**Scripts:** Complete and ready to use
**Documentation:** Comprehensive
**Ready for:** First author processing

---

**Remember:** The system now provides both manual curation (topic outlines) AND automated retrieval (vector search) working together. Vector search finds candidates; manual curation refines and synthesizes.
