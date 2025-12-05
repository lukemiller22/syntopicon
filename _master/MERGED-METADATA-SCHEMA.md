# Merged Metadata Schema for Syntopicon

This schema combines the rich discourse analysis from the Knowledge Elements framework with metadata optimized for cross-author retrieval and chronological analysis.

## Complete Chunk Schema

```json
{
  // === IDENTITY ===
  "id": "augustine_confessions_11_14_17_001",
  "chunk_type": "text",
  "chunk_index": 1,

  // === CONTENT ===
  "text": "[The actual text content - 300-500 words]",
  "embedding": [0.234, -0.123, 0.445, ...],

  // === AUTHOR & WORK (for Syntopicon filtering) ===
  "author": "augustine",
  "author_full": "Augustine of Hippo",
  "author_period": 400,
  "author_dates": "354-430",
  "author_tradition": "patristic",

  "source": "Confessions (Pine-Coffin 1961)",
  "work": "confessions",
  "work_full_title": "Confessions",
  "work_original_title": "Confessiones",
  "work_date": 400,
  "work_genre": "autobiography-theology",

  // === LOCATION (for citation) ===
  "book": "11",
  "chapter": "14",
  "section": "17",
  "location": "Book XI, Ch. 14, §17",
  "structure_path": "[[Confessions]] > [[Book XI: On Time]] > [[The Distension of the Soul]]",

  // === TRANSLATION ===
  "translation": "pine-coffin-1961",
  "translator": "R.S. Pine-Coffin",
  "translation_language": "english",
  "original_language": "latin",

  // === DISCOURSE ANALYSIS (from Knowledge Elements framework) ===
  "metadata": {

    // Concepts: High-level ideas being discussed
    "concepts": [
      "Time",
      "Eternity",
      "Memory",
      "Soul"
    ],

    // Topics: Concept/Topic hierarchical pairs
    "topics": [
      "Time/Nature of Time",
      "Time/Time and Soul",
      "Eternity/Eternal Present vs Temporal Succession",
      "Memory/Temporal Consciousness"
    ],

    // Terms: Distinctive vocabulary with structure
    "terms": [
      "Time/distension of the soul",
      "Eternity/unchanging present",
      "Memory/expectation and memory",
      "Soul/temporal consciousness"
    ],

    // Discourse Elements: Structured objects with exact text quotations
    "discourse_elements": [
      {
        "element": "Semantic/Question",
        "text": "What then is time? If no one asks me, I know; if I wish to explain it to one who asks, I know not."
      },
      {
        "element": "Logical/Paradox",
        "text": "Time seems to exist yet has no duration in the present moment"
      },
      {
        "element": "Semantic/Definition",
        "text": "Time is a distension of the soul - the mind extends itself across past, present, and future"
      },
      {
        "element": "Logical/Conditional",
        "text": "If past and future don't exist, how can they be measured?"
      },
      {
        "element": "Personal/Knowledge",
        "text": "I confess to you, Lord, that I still do not know what time is"
      },
      {
        "element": "Reference/Allusion",
        "text": "The Apostle says that the Lord is patient, but how can he be patient if there is no time?"
      }
    ],

    // Discourse Tags: Clean category/element tags for filtering
    "discourse_tags": [
      "Semantic/Question",
      "Semantic/Definition",
      "Logical/Paradox",
      "Logical/Conditional",
      "Personal/Knowledge",
      "Narrative/Person"
    ],

    // Named Entities: Typed entities mentioned
    "named_entities": [
      "Person/Augustine",
      "Concept/Time",
      "Concept/Eternity",
      "Concept/Soul"
    ],

    // Scripture References: Normalized citations (if any)
    "scripture_references": [],

    // Ideas Tagged: Links to master-ideas.md (grows organically)
    "ideas_tagged": [
      "time",
      "eternity",
      "memory",
      "soul"
    ],

    // Topics Tagged: Specific topic sections this chunk appears in
    "topics_tagged": [
      "time#nature-of-time",
      "time#time-and-consciousness",
      "eternity#temporal-vs-eternal"
    ]
  },

  // === PROCESSING INFO ===
  "processing_stage": "annotated",
  "processing_timestamp": "2024-12-02T18:30:00Z",
  "annotation_method": "anthropic_claude",
  "annotation_model": "claude-sonnet-4-20250929",
  "embedding_model": "text-embedding-3-large",
  "embedding_date": "2024-12-02",

  // === CONTEXT (optional) ===
  "preceding_chunk": "augustine_confessions_11_13_16_001",
  "following_chunk": "augustine_confessions_11_14_18_001",
  "parent_section": "Book XI: On Time"
}
```

## Schema Layers Explained

### Layer 1: Identity & Content
Basic identification and the actual text content with embedding vector.

### Layer 2: Author & Work Metadata (Syntopicon-specific)
Enables "meeting of minds" queries:
```python
query(
    "What is time?",
    authors=["plato", "augustine", "aquinas"],
    period_min=-400,
    period_max=1300
)
```

### Layer 3: Location & Structure
Human-readable citation + hierarchical document structure:
- **location**: Brief citation for references
- **structure_path**: Full breadcrumb showing document hierarchy

### Layer 4: Translation Metadata
Critical for classics where translation choices matter.

### Layer 5: Discourse Analysis (from Knowledge Elements)
Rich semantic tagging using the 161-element framework:

#### **concepts**
High-level ideas (will map to master-ideas.md as it grows)

#### **topics**
Hierarchical Concept/Topic pairs following the structure:
```
Time/Nature of Time
Time/Time and Soul
Eternity/Eternal Present
```

#### **terms**
Distinctive vocabulary with Concept/Term structure:
```
Time/distension of the soul
Eternity/unchanging present
```

#### **discourse_elements**
Structured objects pairing elements with exact text quotations:
```json
{
  "element": "Semantic/Question",
  "text": "What then is time? If no one asks me, I know..."
}
```

**Key principle:** Quote the exact portion of text that exhibits the discourse element. This enables:
- Precise citation when building topic outlines
- Verification that tags match actual content
- Direct quotation in query results
- Analysis of how elements appear across authors

#### **discourse_tags**
Clean tags for filtering (just the category/element):
```
["Semantic/Question", "Logical/Paradox", "Personal/Knowledge"]
```

#### **named_entities**
Typed entities:
```
Person/Augustine
Person/Plato
Place/Hippo
Event/Council of Carthage
Group/Neoplatonists
Work/City of God
Period/Late Antiquity
Ideology/Neoplatonism
```

#### **ideas_tagged**
Links to entries in master-ideas.md (canonical idea names):
```
["time", "eternity", "memory", "soul"]
```

#### **topics_tagged**
Links to specific topic sections in topic-outlines/:
```
["time#nature-of-time", "time#time-and-consciousness"]
```

## Key Advantages of Merged Schema

### 1. Multi-Modal Retrieval

**Semantic Search:**
```python
# Natural language query
query("Augustine on time and memory")
→ Returns chunks via embedding similarity
```

**Structured Filtering:**
```python
# Filter by author, period, discourse elements
query(
    question="What is time?",
    authors=["augustine", "aquinas"],
    discourse_tags=["Logical/Paradox", "Semantic/Definition"],
    period_range=(300, 1300)
)
```

**Topic Navigation:**
```python
# Find all discussions under a topic
query(
    topics_tagged=["time#nature-of-time"]
)
→ Returns all chunks tagged with this topic
```

### 2. Discourse Analysis Depth

The Knowledge Elements framework provides:
- 161 discourse elements across 11 categories
- Captures semantic, logical, rhetorical, symbolic layers
- Enables queries like "Find all paradoxes about time"

### 3. Cross-Author Comparison

Author metadata enables:
- Chronological ordering (show development of idea)
- Tradition filtering (patristic vs scholastic vs reformed)
- "Meeting of minds" queries (select specific authors)

### 4. Integration with Manual Curation

**Vector search** finds candidates:
```python
results = query("divine simplicity", authors=["augustine", "aquinas"])
```

**Manual curation** refines:
- Review discourse_elements to understand what's being said
- Add best passages to topic-outlines/divine-simplicity.md
- Update ideas_tagged for better future retrieval

### 5. Translation Awareness

Track which translation/edition is being used:
- Critical for classics where translations vary significantly
- Enables comparison across translations
- Preserves scholarly rigor

## Backwards Compatibility

### With Your Existing JAMES Schema
✅ All your existing fields are preserved:
- concepts, topics, terms
- discourse_elements, discourse_tags
- scripture_references
- structure_path
- named_entities

### With My Syntopicon Proposal
✅ All my proposed Syntopicon fields are added:
- author/work/period metadata
- translation information
- ideas_tagged (maps to master-ideas.md)
- topics_tagged (maps to topic-outlines/)

## ChromaDB Implementation

```python
import chromadb
from chromadb.config import Settings

# Initialize
client = chromadb.PersistentClient(
    path="/Users/lukemiller/Dropbox/1. Projects/Syntopicon/_master/embeddings"
)

# Create collection
collection = client.create_collection(
    name="syntopicon",
    metadata={"description": "Personal Syntopicon with rich discourse analysis"}
)

# Add document
collection.add(
    ids=["augustine_confessions_11_14_17_001"],
    embeddings=[[0.234, -0.123, ...]],
    documents=["[text content]"],
    metadatas=[{
        # All the metadata from schema above
        "author": "augustine",
        "work": "confessions",
        "location": "Book XI, Ch. 14, §17",
        "concepts": ["Time", "Eternity", "Memory"],
        "discourse_tags": ["Semantic/Question", "Logical/Paradox"],
        "author_period": 400,
        # ... etc
    }]
)

# Query with rich filtering
results = collection.query(
    query_texts=["What is time?"],
    where={
        "$and": [
            {"author": {"$in": ["augustine", "boethius", "aquinas"]}},
            {"discourse_tags": {"$contains": "Logical/Paradox"}}
        ]
    },
    n_results=15
)
```

## Migration Path

### Phase 1: Implement Schema
1. Update embedding scripts to use merged schema
2. Process first author (e.g., Augustine's Confessions)
3. Verify ChromaDB queries work as expected

### Phase 2: Discourse Analysis
1. Use Claude to annotate with discourse_elements
2. Apply Knowledge Elements framework systematically
3. Build discourse_tags for filtering

### Phase 3: Integration
1. Link ideas_tagged to master-ideas.md
2. Link topics_tagged to topic-outlines/
3. Create vocabulary in inventory-of-terms.md

### Phase 4: Scale
1. Process additional authors
2. Refine discourse tagging based on patterns
3. Optimize queries and filters

## Files to Update

1. **EMBEDDINGS-SCHEMA.md** - Update with merged schema
2. **Author template** - Add discourse analysis section
3. **Embedding scripts** - Implement full schema
4. **Query examples** - Show multi-modal retrieval

---

**Status:** Ready for implementation

This merged schema preserves all the richness of your Knowledge Elements discourse analysis while adding the author/work metadata needed for Syntopicon's "meeting of minds" use case.
