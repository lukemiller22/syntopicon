# Embeddings Architecture

This document describes how source texts are vectorized and stored for semantic search.

**⚠️ IMPORTANT:** See `MERGED-METADATA-SCHEMA.md` for the complete, unified metadata schema that combines Syntopicon retrieval metadata with Knowledge Elements discourse analysis.

## Design Philosophy

**Goal:** Enable "meeting of minds" queries where specific authors can be召oned to discuss concepts

**Example Query:**
```
"What is time?"
→ Ask Augustine, Boethius, and Aquinas
→ Return most relevant passages from just those three
→ Preserve attribution and location
```

## Architecture: Central Database with Rich Metadata

### Location
```
_master/embeddings/syntopicon.db (or .vectordb)
```

All author sources are embedded into a **single vector database** with rich metadata enabling:
- Author-specific filtering
- Work-specific filtering
- Chronological filtering
- Cross-author relevance ranking

### Why Central vs. Per-Author?

**Central Database Advantages:**
- Single query for multiple authors
- Easy relevance ranking across authors
- Efficient "meeting of minds" retrieval
- Scales gracefully to 50+ authors

**Per-Author Alternative:**
- More modular (update one author without touching others)
- Smaller individual databases
- But requires N queries for N authors
- Complex result aggregation

**Decision:** Central database for operational simplicity and query performance

## Metadata Schema

Each embedded chunk carries this metadata:

```json
{
  // === AUTHOR IDENTITY ===
  "author": "augustine",
  "author_full": "Augustine of Hippo",
  "author_period": 400,
  "author_dates": "354-430",
  "author_tradition": "patristic",

  // === WORK IDENTITY ===
  "work": "confessions",
  "work_full_title": "Confessions",
  "work_original_title": "Confessiones",
  "work_date": 400,
  "work_genre": "autobiography-theology",

  // === LOCATION (for citation) ===
  "book": "11",
  "chapter": "14",
  "section": "17",
  "location": "Book XI, Ch. 14, §17",  // Human-readable
  "chunk_id": "augustine_confessions_11_14_17_001",

  // === TEXT CONTENT ===
  "content": "[The actual text chunk - 300-500 words]",
  "chunk_size_words": 347,
  "chunk_index": 1,  // If section split into multiple chunks

  // === TRANSLATION INFO ===
  "translation": "pine-coffin-1961",
  "translator": "R.S. Pine-Coffin",
  "translation_language": "english",
  "original_language": "latin",

  // === SEMANTIC TAGS (from manual analysis) ===
  "ideas_tagged": ["time", "memory", "eternity"],  // From topic outlines
  "topics_tagged": ["nature-of-time", "time-and-soul"],

  // === EMBEDDING ===
  "embedding": [0.234, -0.123, 0.445, ...],  // Vector
  "embedding_model": "text-embedding-3-large",
  "embedding_date": "2024-12-02",

  // === CONTEXT (optional) ===
  "preceding_chunk": "augustine_confessions_11_14_16_001",
  "following_chunk": "augustine_confessions_11_14_18_001",
  "parent_section": "Book XI - On Time"
}
```

## Chunking Strategy

### Approach: Semantic Units with Overlap

**Chunk Size:** 300-500 words
- Large enough to capture complete thoughts
- Small enough for precise retrieval
- Aligns with typical paragraph or argument unit

**Overlap:** 50-100 words
- Preserves context across chunk boundaries
- Prevents losing meaning at artificial splits

**Structure Preservation:**
- Respect natural discourse boundaries (paragraphs, sections)
- Don't split mid-sentence or mid-argument
- Keep hierarchical location (Book > Chapter > Section)

### Example Chunking: Augustine's *Confessions* Book XI

```
Original structure:
Book XI
  Chapter 13 - "Before creation there was no time"
    Section 15-16 [~400 words]
    Section 17-18 [~600 words - needs split]
  Chapter 14 - "What God was doing before creation"
    Section 19 [~300 words]

Chunked output:
- augustine_confessions_11_13_15-16_001 [400 words, complete]
- augustine_confessions_11_13_17-18_001 [350 words, part 1]
- augustine_confessions_11_13_17-18_002 [300 words, part 2 with 50-word overlap]
- augustine_confessions_11_14_19_001 [300 words, complete]
```

## Embedding Model

**Recommended:** `text-embedding-3-large` (OpenAI)

**Characteristics:**
- 3072 dimensions
- Trained on diverse text including philosophical/theological
- Good at capturing conceptual similarity
- Handles classical translations well

**Alternatives:**
- `voyage-large-2-instruct` - Optimized for retrieval
- `embed-english-v3` (Cohere) - Strong on academic text
- `all-mpnet-base-v2` (local) - If self-hosted preferred

**Consistency:** Once chosen, stick with same model across all embeddings

## Vector Database

**Recommended:** Qdrant or ChromaDB

### Qdrant
**Pros:**
- Excellent metadata filtering (crucial for author selection)
- Fast payload-based queries
- Good Python SDK
- Can run local or cloud

**Example Query:**
```python
from qdrant_client import QdrantClient

results = client.search(
    collection_name="syntopicon",
    query_vector=embed("What is time?"),
    query_filter={
        "must": [
            {"key": "author", "match": {"any": ["augustine", "boethius", "aquinas"]}}
        ]
    },
    limit=15
)
```

### ChromaDB
**Pros:**
- Simple Python API
- Persistent local storage
- Good for getting started

**Example Query:**
```python
import chromadb

results = collection.query(
    query_texts=["What is time?"],
    where={"author": {"$in": ["augustine", "boethius", "aquinas"]}},
    n_results=15
)
```

## Query Patterns

### Pattern 1: Single Author, Open Question
```python
query(
    question="What does Augustine say about grace?",
    authors=["augustine"],
    max_results=10
)
```

### Pattern 2: Multiple Authors, Specific Concept
```python
query(
    question="Nature of time",
    authors=["plato", "aristotle", "augustine", "aquinas"],
    max_results=20
)
```

### Pattern 3: Historical Development
```python
query(
    question="Divine simplicity",
    authors=ALL,  # or leave empty
    sort_by="chronological",
    max_results=30
)
```

### Pattern 4: Filtered by Period
```python
query(
    question="Natural law",
    period_min=-400,  # 400 BCE
    period_max=1300,  # 1300 CE
    max_results=15
)
```

### Pattern 5: Within Specific Works
```python
query(
    question="Virtue and happiness",
    authors=["aristotle"],
    works=["nicomachean-ethics"],
    max_results=10
)
```

## Workflow

### Adding New Source to Embeddings

1. **Prepare source text**
   - Format as markdown with structure
   - Add metadata header
   - Save in `authors/{author}/sources/{work}.md`

2. **Generate embeddings**
   ```bash
   python scripts/embed_source.py \
     --author augustine \
     --work confessions \
     --source authors/augustine/sources/confessions.md \
     --chunk-size 400 \
     --overlap 75
   ```

3. **Verify**
   ```bash
   python scripts/verify_embeddings.py \
     --author augustine \
     --work confessions
   ```

4. **Update tracking**
   - Mark work as embedded in `authors/augustine/sources/README.md`
   - Update count in main `README.md`

### Updating Existing Embeddings

When source text is corrected or expanded:

1. **Delete old chunks**
   ```python
   delete_chunks(author="augustine", work="confessions")
   ```

2. **Re-embed**
   ```bash
   python scripts/embed_source.py ...
   ```

3. **Verify no orphaned chunks**

## Integration with Manual Tagging

The vector search complements (doesn't replace) manual topic outlines:

**Vector Search:**
- Quick discovery: "Find where Augustine discusses X"
- Broad exploration: "What do these 5 authors say about Y?"
- Unexpected connections: "Similar concepts across authors"

**Manual Topic Outlines:**
- Curated selections of key passages
- Explicit cross-references
- Synthesized commentary
- Historical development narrative

**Workflow:**
1. Use vector search to find candidate passages
2. Read and evaluate in context
3. Add best passages to topic outlines
4. Tag chunks with `ideas_tagged` for future filtering

## Quality Metrics

### Coverage
- **Authors embedded:** [count]
- **Works embedded:** [count]
- **Total chunks:** [count]
- **Date range:** [earliest] to [latest]

### Retrieval Performance
- **Query latency:** Target <100ms for filtered queries
- **Relevance:** Manual spot-check of top-10 results
- **Recall:** Can find known passages with natural language queries

## Maintenance

### Regular Tasks
- Verify embedding consistency across authors
- Check for duplicate chunks
- Update metadata as understanding improves
- Re-embed if model upgraded

### Monitoring
- Query patterns (what gets asked?)
- Result quality (are results useful?)
- Coverage gaps (underrepresented authors/topics?)

---

## Getting Started

### Phase 1: First Author
1. Choose author with 1-2 major works
2. Prepare source texts
3. Generate embeddings
4. Test queries

### Phase 2: Expand Coverage
1. Add 3-5 more authors
2. Test cross-author queries
3. Refine chunking if needed
4. Begin manual tagging integration

### Phase 3: Scale
1. Add remaining priority authors
2. Optimize query performance
3. Build query interface/tools
4. Integrate with topic outline workflow

---

**Current Status:**
- Embeddings database: Not yet created
- Authors embedded: 0
- Works embedded: 0
- Total chunks: 0
