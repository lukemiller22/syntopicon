# Author Map Schema

Author maps provide chapter/section-level summaries with embeddings for efficient hierarchical retrieval.

## Purpose

Author maps enable a two-tier retrieval system:

1. **Coarse-grained retrieval** (author maps): Find relevant chapters/sections
2. **Fine-grained retrieval** (chunk embeddings): Find specific passages within those sections

This allows efficient "author expert" queries:
```python
# First: Find relevant chapters from Augustine about time
chapters = query_author_map("augustine", "What does Augustine say about time?")
# Returns: ["Confessions Book XI", "City of God Book XI"]

# Then: Dive into chunks within those chapters
passages = query_chunks(
    "nature of time and eternity",
    author="augustine",
    chapters=["confessions_book_11"]
)
```

## File Location

```
authors/{author}/author-map.jsonl
```

Each author folder contains a single `author-map.jsonl` file with all their chapter/section summaries.

## JSONL Schema

Each line in the jsonl file represents one structural unit (book, chapter, section, subsection):

```json
{
  "id": "augustine_confessions_book_11",
  "map_type": "book",
  "author": "augustine",
  "author_full": "Augustine of Hippo",
  "source": "confessions",
  "work_full_title": "Confessions",

  "structure": {
    "book": "11",
    "chapter": null,
    "section": null,
    "name": "Book XI: On Time and Eternity",
    "structure_path": "[[Confessions]] > [[Book XI]]"
  },

  "summary": "Augustine explores the paradoxical nature of time, arguing that time exists as a 'distension of the soul' rather than as an objective reality. He examines what God was doing before creation, the relationship between time and eternity, and how the human mind measures time through memory and expectation. The book culminates in Augustine's view that time is fundamentally subjective, existing in the mind's ability to extend itself across past, present, and future.",

  "key_concepts": ["Time", "Eternity", "Creation", "Memory", "Soul"],
  "key_topics": ["Time/Nature of Time", "Eternity/Eternal Present", "Creation/Before Creation"],
  "key_terms": ["distension of the soul", "eternal present", "threefold present"],

  "word_count": 8500,
  "estimated_reading_time": "35 minutes",

  "children": [
    "augustine_confessions_11_ch_13",
    "augustine_confessions_11_ch_14",
    "augustine_confessions_11_ch_15"
  ],
  "parent": "augustine_confessions",

  "embedding": [0.234, -0.123, 0.445, ...],
  "embedding_model": "text-embedding-3-large",
  "embedding_date": "2024-12-02"
}
```

## Hierarchical Structure

Author maps capture multiple levels of structure:

### Level 1: Work
```json
{
  "id": "augustine_confessions",
  "map_type": "work",
  "structure": {
    "name": "Confessions",
    "structure_path": "[[Confessions]]"
  },
  "summary": "Augustine's spiritual autobiography tracing his journey from Manichaean skepticism through neo-Platonism to Christian faith...",
  "children": ["augustine_confessions_book_1", "augustine_confessions_book_2", ...]
}
```

### Level 2: Book/Part
```json
{
  "id": "augustine_confessions_book_11",
  "map_type": "book",
  "structure": {
    "book": "11",
    "name": "Book XI: On Time and Eternity",
    "structure_path": "[[Confessions]] > [[Book XI]]"
  },
  "summary": "Augustine explores the paradoxical nature of time...",
  "parent": "augustine_confessions",
  "children": ["augustine_confessions_11_ch_13", "augustine_confessions_11_ch_14"]
}
```

### Level 3: Chapter
```json
{
  "id": "augustine_confessions_11_ch_14",
  "map_type": "chapter",
  "structure": {
    "book": "11",
    "chapter": "14",
    "name": "Chapter 14: What is Time?",
    "structure_path": "[[Confessions]] > [[Book XI]] > [[Chapter 14]]"
  },
  "summary": "Augustine poses his famous question about the nature of time and acknowledges the paradox: if no one asks him, he knows what time is, but if he tries to explain it, he does not know.",
  "parent": "augustine_confessions_book_11",
  "children": ["augustine_confessions_11_14_sec_17", "augustine_confessions_11_14_sec_18"]
}
```

### Level 4: Section
```json
{
  "id": "augustine_confessions_11_14_sec_17",
  "map_type": "section",
  "structure": {
    "book": "11",
    "chapter": "14",
    "section": "17",
    "name": "The Paradox of Time",
    "structure_path": "[[Confessions]] > [[Book XI]] > [[Chapter 14]] > [[Section 17]]"
  },
  "summary": "Augustine articulates the central paradox: the past no longer exists, the future does not yet exist, and the present has no duration - yet we speak meaningfully about measuring time.",
  "parent": "augustine_confessions_11_ch_14",
  "children": []
}
```

## Map Types

- **work**: Entire work (e.g., Confessions, City of God)
- **book**: Major division (e.g., Book XI)
- **part**: Alternative to book (e.g., Part I)
- **chapter**: Chapter within a book
- **section**: Numbered section within a chapter
- **heading**: Named subsection with heading

## Summary Guidelines

Summaries should:

1. **Be substantive** (100-300 words depending on level)
2. **Capture main arguments/themes**
3. **Include key terminology** used in that section
4. **Note distinctive moves** (paradoxes raised, definitions given, objections addressed)
5. **Reference other authors** if explicitly mentioned
6. **Use author's own language** where possible

### Example Good Summary

```
"Augustine explores the paradoxical nature of time, arguing that time exists as a
'distension of the soul' rather than as an objective reality. He examines what God
was doing before creation, the relationship between time and eternity, and how the
human mind measures time through memory and expectation. The book culminates in
Augustine's view that time is fundamentally subjective, existing in the mind's
ability to extend itself across past, present, and future."
```

### Example Bad Summary

```
"Augustine talks about time."
```

## ChromaDB Storage

Author maps are stored in a **separate ChromaDB collection**:

```python
# Create separate collection for author maps
author_maps_collection = chroma_client.get_or_create_collection(
    name="syntopicon_author_maps",
    metadata={"description": "Chapter/section summaries for hierarchical retrieval"}
)

# Add author map entry
author_maps_collection.add(
    ids=["augustine_confessions_book_11"],
    embeddings=[[0.234, -0.123, ...]],
    documents=[summary_text],
    metadatas=[{
        "author": "augustine",
        "source": "confessions",
        "map_type": "book",
        "book": "11",
        "name": "Book XI: On Time and Eternity",
        "key_concepts": ["Time", "Eternity", "Creation"],
        "parent": "augustine_confessions",
        "has_children": True
    }]
)
```

## Query Patterns

### Pattern 1: Find Relevant Chapters

```python
# Query author maps to find which chapters discuss a topic
chapters = author_maps_collection.query(
    query_texts=["What does Augustine say about time and eternity?"],
    where={"author": "augustine"},
    n_results=5
)

# Returns: Confessions Book XI, City of God Book XI, etc.
```

### Pattern 2: Hierarchical Drill-Down

```python
# Step 1: Find relevant chapters
chapters = query_author_map("augustine", "divine simplicity")

# Step 2: Query chunks within those chapters
passages = collection.query(
    query_texts=["divine simplicity"],
    where={
        "$and": [
            {"author": "augustine"},
            {"book": {"$in": [ch["book"] for ch in chapters]}}
        ]
    },
    n_results=20
)
```

### Pattern 3: Cross-Author Chapter Comparison

```python
# Find which chapters from multiple authors discuss a topic
chapters = author_maps_collection.query(
    query_texts=["nature of time"],
    where={"author": {"$in": ["augustine", "boethius", "aquinas"]}},
    n_results=10
)

# Shows: Augustine Confessions XI, Boethius Consolation V, Aquinas ST I Q.10
```

### Pattern 4: Structural Navigation

```python
# Get all children of a book
book_chapters = author_maps_collection.query(
    query_texts=[""],
    where={"parent": "augustine_confessions_book_11"},
    n_results=100
)

# Or get parent context
book = author_maps_collection.get(
    ids=["augustine_confessions_book_11"]
)
```

## Generation Workflow

1. **Parse source structure**
   - Identify books, chapters, sections from markdown headings
   - Build hierarchical tree

2. **Generate summaries**
   - Use Claude to summarize each structural unit
   - Extract key concepts/topics/terms
   - Embed summaries with same model as chunks

3. **Build parent-child links**
   - Track hierarchy with parent/children fields
   - Enable bidirectional navigation

4. **Store in jsonl**
   - One line per structural unit
   - Store in `authors/{author}/author-map.jsonl`

5. **Load into ChromaDB**
   - Separate collection from chunks
   - Enable efficient hierarchical queries

## Integration with Chunk Embeddings

Both systems work together:

```python
def query_author_on_topic(author: str, topic: str, max_passages: int = 20):
    """
    Two-tier retrieval:
    1. Find relevant chapters via author map
    2. Find specific passages within those chapters
    """

    # Tier 1: Find relevant chapters
    chapters = author_maps_collection.query(
        query_texts=[topic],
        where={"author": author},
        n_results=3
    )

    relevant_books = [ch["metadata"]["book"] for ch in chapters["metadatas"][0]]

    # Tier 2: Find passages within those chapters
    passages = collection.query(
        query_texts=[topic],
        where={
            "$and": [
                {"author": author},
                {"book": {"$in": relevant_books}}
            ]
        },
        n_results=max_passages
    )

    return {
        "chapters": chapters,
        "passages": passages
    }
```

## Advantages

1. **Efficiency**: Query fewer embeddings at chapter level first
2. **Context**: Know which sections discuss a topic before diving into chunks
3. **Navigation**: Browse structure before searching
4. **Scope control**: Limit chunk searches to relevant chapters
5. **Overview**: Get author's overall approach to a topic
6. **Meeting preparation**: Quickly determine if an author should be "at the table"

## Maintenance

- **Update when source changes**: Re-generate summaries if text significantly revised
- **Regenerate periodically**: As understanding improves, summaries can be refined
- **Consistency**: Use same embedding model as chunk embeddings
- **Validation**: Ensure parent-child links are correct

---

**Status**: Ready for implementation

See `generate-author-map.py` for generation script.
