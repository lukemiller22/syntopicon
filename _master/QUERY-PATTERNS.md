# Query Patterns for Syntopicon

This document shows practical query patterns using the merged metadata schema with ChromaDB.

## Setup

```python
import chromadb
import json
from openai import OpenAI

# Initialize
chroma_client = chromadb.PersistentClient(
    path="/Users/lukemiller/Dropbox/1. Projects/Syntopicon/_master/embeddings"
)
collection = chroma_client.get_collection("syntopicon")

openai_client = OpenAI()

def embed_query(text):
    """Generate embedding for query text"""
    response = openai_client.embeddings.create(
        model="text-embedding-3-large",
        input=text
    )
    return response.data[0].embedding
```

## Pattern 1: Basic "Meeting of Minds"

**Goal:** Ask specific authors about a concept

```python
# "What do Augustine, Boethius, and Aquinas say about time?"

query_vector = embed_query("What is time? How does it relate to eternity?")

results = collection.query(
    query_embeddings=[query_vector],
    where={
        "author": {"$in": ["augustine", "boethius", "aquinas"]}
    },
    n_results=15
)

# Results are ranked by relevance across all three authors
for result in results['documents'][0]:
    metadata = results['metadatas'][0][results['documents'][0].index(result)]
    print(f"{metadata['author_full']} - {metadata['location']}")
    print(f"  {result[:200]}...\n")
```

## Pattern 2: Discourse Element Filtering

**Goal:** Find specific types of discourse (e.g., paradoxes, definitions, questions)

```python
# "Show me all paradoxes Augustine raises about time"

query_vector = embed_query("paradoxes about time")

results = collection.query(
    query_embeddings=[query_vector],
    where={
        "$and": [
            {"author": "augustine"},
            {"discourse_tags": {"$contains": "Logical/Paradox"}},
            {"concepts": {"$contains": "Time"}}
        ]
    },
    n_results=10
)

# Extract discourse elements
for i, metadata in enumerate(results['metadatas'][0]):
    discourse_elements = json.loads(metadata['discourse_elements'])
    paradoxes = [elem for elem in discourse_elements if elem['element'] == 'Logical/Paradox']

    print(f"{metadata['location']}:")
    for paradox in paradoxes:
        print(f"  Paradox: \"{paradox['text']}\"")
```

## Pattern 3: Chronological Development

**Goal:** Trace how an idea developed across centuries

```python
# "How did understanding of divine simplicity develop from Augustine to Aquinas?"

query_vector = embed_query("divine simplicity")

results = collection.query(
    query_embeddings=[query_vector],
    where={
        "$and": [
            {"author_period": {"$gte": 300}},  # 300 CE onwards
            {"author_period": {"$lte": 1300}},  # Up to 1300 CE
            {"concepts": {"$contains": "Divine Attributes"}}
        ]
    },
    n_results=30
)

# Sort by chronological period
sorted_results = sorted(
    zip(results['metadatas'][0], results['documents'][0]),
    key=lambda x: x[0]['author_period']
)

for metadata, text in sorted_results:
    print(f"[{metadata['author_period']}] {metadata['author_full']}")
    print(f"  {metadata['work_full_title']}, {metadata['location']}")
    print(f"  {text[:150]}...\n")
```

## Pattern 4: Concept + Topic Filtering

**Goal:** Find discussions of specific topics under concepts

```python
# "Find passages discussing 'Faith/Justification by Faith'"

query_vector = embed_query("justification by faith alone")

results = collection.query(
    query_embeddings=[query_vector],
    where={
        "topics": {"$contains": "Faith/Justification"}
    },
    n_results=20
)

# Group by author
from collections import defaultdict
by_author = defaultdict(list)

for metadata, text in zip(results['metadatas'][0], results['documents'][0]):
    by_author[metadata['author_full']].append({
        'location': metadata['location'],
        'text': text,
        'topics': metadata['topics']
    })

for author, passages in by_author.items():
    print(f"\n{author}:")
    for passage in passages:
        print(f"  {passage['location']}")
        print(f"  Topics: {', '.join(passage['topics'])}")
        print(f"  {passage['text'][:200]}...\n")
```

## Pattern 5: Term-Based Discovery

**Goal:** Find how different authors use distinctive terminology

```python
# "How do authors describe 'grace'?"

query_vector = embed_query("nature and operation of grace")

results = collection.query(
    query_embeddings=[query_vector],
    where={
        "terms": {"$contains": "Grace/"}  # Any term under Grace concept
    },
    n_results=25
)

# Extract and display terms
term_usage = {}
for metadata in results['metadatas'][0]:
    author = metadata['author_full']
    terms = [t for t in metadata['terms'] if t.startswith('Grace/')]

    if author not in term_usage:
        term_usage[author] = set()
    term_usage[author].update(terms)

print("How authors describe 'Grace':\n")
for author, terms in term_usage.items():
    print(f"{author}:")
    for term in sorted(terms):
        print(f"  - {term}")
```

## Pattern 6: Definitions and Examples

**Goal:** Collect how concepts are defined across authors

```python
# "How is 'justice' defined?"

query_vector = embed_query("definition of justice")

results = collection.query(
    query_embeddings=[query_vector],
    where={
        "$and": [
            {"concepts": {"$contains": "Justice"}},
            {"discourse_tags": {"$contains": "Semantic/Definition"}}
        ]
    },
    n_results=15
)

for metadata, text in zip(results['metadatas'][0], results['documents'][0]):
    # Extract definition discourse elements
    discourse_elements = json.loads(metadata['discourse_elements'])
    definitions = [elem for elem in discourse_elements if elem['element'] == 'Semantic/Definition']

    if definitions:
        print(f"{metadata['author_full']} ({metadata['author_period']}):")
        print(f"  {metadata['location']}")
        for defn in definitions:
            print(f"  Definition: \"{defn['text']}\"")
        print()
```

## Pattern 7: Questions Raised

**Goal:** Find questions authors ask about a topic

```python
# "What questions do authors raise about free will?"

query_vector = embed_query("free will and determinism")

results = collection.query(
    query_embeddings=[query_vector],
    where={
        "$and": [
            {"concepts": {"$contains": "Will"}},
            {"discourse_tags": {"$contains": "Semantic/Question"}}
        ]
    },
    n_results=20
)

print("Questions about Free Will:\n")
for metadata in results['metadatas'][0]:
    discourse_elements = json.loads(metadata['discourse_elements'])
    questions = [elem for elem in discourse_elements if elem['element'] == 'Semantic/Question']

    if questions:
        print(f"{metadata['author_full']} - {metadata['work_full_title']}:")
        for q in questions:
            print(f"  Q: \"{q['text']}\"")
        print()
```

## Pattern 8: Metaphorical Language

**Goal:** Analyze how authors use metaphors for concepts

```python
# "What metaphors are used for God?"

query_vector = embed_query("metaphors and analogies for God")

results = collection.query(
    query_embeddings=[query_vector],
    where={
        "$and": [
            {"concepts": {"$contains": "God"}},
            {"discourse_tags": {"$contains": "Symbolic/Metaphor"}}
        ]
    },
    n_results=20
)

print("Metaphors for God:\n")
for metadata in results['metadatas'][0]:
    discourse_elements = json.loads(metadata['discourse_elements'])
    metaphors = [elem for elem in discourse_elements if elem['element'] == 'Symbolic/Metaphor']

    if metaphors:
        print(f"{metadata['author_full']}:")
        for metaphor in metaphors:
            print(f"  \"{metaphor['text']}\"")
        print()
```

## Pattern 9: Rhetorical Moves

**Goal:** Study argumentation patterns

```python
# "How do authors make concessions in arguments about predestination?"

query_vector = embed_query("predestination arguments objections")

results = collection.query(
    query_embeddings=[query_vector],
    where={
        "$and": [
            {"concepts": {"$contains": "Predestination"}},
            {"discourse_tags": {"$in": ["Rhetorical/Concession", "Logical/Objection"]}}
        ]
    },
    n_results=15
)

for metadata in results['metadatas'][0]:
    discourse_elements = json.loads(metadata['discourse_elements'])

    concessions = [elem for elem in discourse_elements if 'Concession' in elem['element']]
    objections = [elem for elem in discourse_elements if 'Objection' in elem['element']]

    if concessions or objections:
        print(f"{metadata['author_full']} - {metadata['location']}:")
        for elem in concessions:
            print(f"  Concession: \"{elem['text']}\"")
        for elem in objections:
            print(f"  Objection: \"{elem['text']}\"")
        print()
```

## Pattern 10: Building Topic Outlines

**Goal:** Find candidate passages for manual curation

```python
# "I'm building a topic outline for TIME - find relevant passages"

query_vector = embed_query(
    "nature of time, measurement of time, relationship between time and eternity, "
    "subjective vs objective time, beginning and end of time"
)

results = collection.query(
    query_embeddings=[query_vector],
    where={
        "$or": [
            {"concepts": {"$contains": "Time"}},
            {"concepts": {"$contains": "Eternity"}},
            {"topics": {"$contains": "Time/"}}
        ]
    },
    n_results=50
)

# Group by author and rank by relevance
by_author = {}
for i, metadata in enumerate(results['metadatas'][0]):
    author = metadata['author_full']
    if author not in by_author:
        by_author[author] = []

    by_author[author].append({
        'location': metadata['location'],
        'text': results['documents'][0][i],
        'discourse_tags': metadata['discourse_tags'],
        'distance': results['distances'][0][i]  # Lower = more relevant
    })

# Show top passages per author
print("Candidate passages for TIME topic outline:\n")
for author, passages in sorted(by_author.items()):
    print(f"{author}:")
    # Show top 3 per author
    for passage in sorted(passages, key=lambda x: x['distance'])[:3]:
        print(f"  {passage['location']} (relevance: {1 - passage['distance']:.3f})")
        print(f"    Tags: {', '.join(passage['discourse_tags'][:5])}")
        print(f"    \"{passage['text'][:150]}...\"")
    print()
```

## Pattern 11: Translation Comparison

**Goal:** Compare how different translations render key passages

```python
# "Compare translations of Augustine on time"

results = collection.query(
    query_embeddings=[embed_query("what is time")],
    where={
        "$and": [
            {"author": "augustine"},
            {"work": "confessions"},
            {"book": "11"}
        ]
    },
    n_results=30
)

# Group by translation
by_translation = {}
for metadata, text in zip(results['metadatas'][0], results['documents'][0]):
    trans = metadata['translation']
    if trans not in by_translation:
        by_translation[trans] = []
    by_translation[trans].append({
        'location': metadata['location'],
        'text': text
    })

print("Augustine on Time (different translations):\n")
for translation, passages in by_translation.items():
    print(f"\n{translation} - {passages[0]['location']}:")
    print(f"  {passages[0]['text'][:300]}...")
```

## Pattern 12: Multi-Layer Query

**Goal:** Combine multiple filtering criteria

```python
# "Find patristic authors discussing grace using metaphorical language,
#  particularly addressing objections"

query_vector = embed_query("grace metaphors objections answered")

results = collection.query(
    query_embeddings=[query_vector],
    where={
        "$and": [
            {"author_tradition": "patristic"},
            {"author_period": {"$lte": 700}},  # Through 700 CE
            {"concepts": {"$contains": "Grace"}},
            {"discourse_tags": {"$contains": "Symbolic/Metaphor"}},
            {"discourse_tags": {"$contains": "Logical/Objection"}}
        ]
    },
    n_results=20
)

for metadata in results['metadatas'][0]:
    discourse_elements = json.loads(metadata['discourse_elements'])

    metaphors = [e for e in discourse_elements if 'Metaphor' in e['element']]
    objections = [e for e in discourse_elements if 'Objection' in e['element']]

    print(f"{metadata['author_full']} ({metadata['author_period']}):")
    print(f"  {metadata['work_full_title']}, {metadata['location']}")

    if metaphors:
        print(f"  Metaphor: \"{metaphors[0]['text']}\"")
    if objections:
        print(f"  Objection: \"{objections[0]['text']}\"")
    print()
```

## Helper Functions

### Pretty Print Results

```python
def print_results(results, show_discourse=True, max_text_len=200):
    """Format and print query results"""
    for i, (metadata, text) in enumerate(zip(results['metadatas'][0], results['documents'][0])):
        print(f"\n{i+1}. {metadata['author_full']} - {metadata['location']}")
        print(f"   {metadata['work_full_title']} ({metadata['author_period']})")

        if show_discourse:
            print(f"   Tags: {', '.join(metadata['discourse_tags'][:5])}")

        print(f"   \"{text[:max_text_len]}{'...' if len(text) > max_text_len else ''}\"")

        if show_discourse and 'discourse_elements' in metadata:
            elements = json.loads(metadata['discourse_elements'])
            if elements:
                print(f"   Key element: {elements[0]['element']}")
```

### Extract Specific Discourse Elements

```python
def extract_discourse_elements(metadata, element_type):
    """Extract all discourse elements of a specific type"""
    discourse_elements = json.loads(metadata['discourse_elements'])
    return [elem for elem in discourse_elements if element_type in elem['element']]

# Usage
metaphors = extract_discourse_elements(metadata, 'Metaphor')
questions = extract_discourse_elements(metadata, 'Question')
definitions = extract_discourse_elements(metadata, 'Definition')
```

### Build Author Comparison Matrix

```python
def compare_authors_on_concept(concept, authors, n_per_author=5):
    """Build comparison matrix of how authors discuss a concept"""

    comparison = {}

    for author in authors:
        query_vector = embed_query(concept)

        results = collection.query(
            query_embeddings=[query_vector],
            where={
                "$and": [
                    {"author": author},
                    {"concepts": {"$contains": concept}}
                ]
            },
            n_results=n_per_author
        )

        comparison[author] = [
            {
                'location': m['location'],
                'text': t[:200],
                'tags': m['discourse_tags']
            }
            for m, t in zip(results['metadatas'][0], results['documents'][0])
        ]

    return comparison

# Usage
comparison = compare_authors_on_concept(
    "Grace",
    ["augustine", "aquinas", "luther"]
)

for author, passages in comparison.items():
    print(f"\n{author.title()} on Grace:")
    for p in passages:
        print(f"  {p['location']}: \"{p['text']}...\"")
```

---

## Best Practices

1. **Start broad, then filter** - Use semantic search first, then add metadata filters
2. **Verify discourse elements** - Check that quoted text actually matches the tags
3. **Combine with manual curation** - Vector search finds candidates; human judgment curates
4. **Track query patterns** - Note which patterns work best for your research questions
5. **Use chronological sorting** - Often reveals intellectual development
6. **Compare across traditions** - Different traditions may discuss same concept differently
7. **Export for topic outlines** - Save query results as starting point for manual outlines

---

## Author Map Queries

Author maps provide chapter/section-level summaries for efficient hierarchical retrieval. See `AUTHOR-MAP-SCHEMA.md` for details.

### Setup for Author Maps

```python
# Get author maps collection (separate from chunks)
author_maps_collection = chroma_client.get_collection("syntopicon_author_maps")

def query_author_map(author, query_text, n_results=5):
    """Query author maps for relevant chapters/sections"""
    query_vector = embed_query(query_text)

    results = author_maps_collection.query(
        query_embeddings=[query_vector],
        where={"author": author},
        n_results=n_results
    )

    return results
```

### Pattern 13: Two-Tier Hierarchical Retrieval

**Goal:** Find relevant chapters first, then dive into specific passages

```python
# "What does Augustine say about time?"

# Tier 1: Find relevant chapters
chapters = author_maps_collection.query(
    query_texts=["What is time? nature of time, temporal consciousness"],
    where={"author": "augustine"},
    n_results=3
)

print("Relevant chapters:")
for metadata in chapters['metadatas'][0]:
    print(f"  {metadata['name']}")
    print(f"  Summary: {chapters['documents'][0][chapters['metadatas'][0].index(metadata)][:200]}...")
    print()

# Tier 2: Get passages within those chapters
relevant_books = [m['book'] for m in chapters['metadatas'][0] if 'book' in m]

passages = collection.query(
    query_texts=["What is time? How is it measured?"],
    where={
        "$and": [
            {"author": "augustine"},
            {"book": {"$in": relevant_books}}
        ]
    },
    n_results=10
)

print("\nSpecific passages:")
for metadata, text in zip(passages['metadatas'][0], passages['documents'][0]):
    print(f"{metadata['location']}")
    print(f"  {text[:200]}...\n")
```

### Pattern 14: Cross-Author Chapter Discovery

**Goal:** Find which chapters from multiple authors discuss a topic

```python
# "Which chapters discuss the nature of time across patristic and scholastic traditions?"

chapters = author_maps_collection.query(
    query_texts=["nature of time, temporal consciousness, time and eternity"],
    where={
        "author": {"$in": ["augustine", "boethius", "anselm", "aquinas"]}
    },
    n_results=10
)

# Group by author
from collections import defaultdict
by_author = defaultdict(list)

for metadata, summary in zip(chapters['metadatas'][0], chapters['documents'][0]):
    by_author[metadata['author_full']].append({
        'name': metadata['name'],
        'summary': summary,
        'structure_path': metadata['structure_path']
    })

for author, chapter_list in by_author.items():
    print(f"\n{author}:")
    for chapter in chapter_list:
        print(f"  {chapter['name']}")
        print(f"    {chapter['summary'][:150]}...")
```

### Pattern 15: Quick Author Overview

**Goal:** Get a sense of what an author discusses before querying chunks

```python
# "What topics does Augustine cover in Confessions?"

# Query at work level
work_summary = author_maps_collection.query(
    query_texts=[""],
    where={
        "$and": [
            {"author": "augustine"},
            {"source": "confessions"},
            {"map_type": "work"}
        ]
    },
    n_results=1
)

print("Work Summary:")
print(work_summary['documents'][0][0])
print("\nKey Concepts:", work_summary['metadatas'][0][0]['key_concepts'])
print("Key Topics:", work_summary['metadatas'][0][0]['key_topics'])

# Get all books
books = author_maps_collection.query(
    query_texts=[""],
    where={
        "$and": [
            {"author": "augustine"},
            {"source": "confessions"},
            {"map_type": "book"}
        ]
    },
    n_results=20
)

print("\n\nBooks:")
for metadata, summary in zip(books['metadatas'][0], books['documents'][0]):
    print(f"\n{metadata['name']}:")
    print(f"  {summary[:200]}...")
    print(f"  Concepts: {', '.join(metadata['key_concepts'][:5])}")
```

### Pattern 16: Concept-Focused Chapter Search

**Goal:** Find which chapters focus on a specific concept

```python
# "Which chapters focus primarily on Grace?"

grace_chapters = author_maps_collection.query(
    query_texts=["nature of grace, divine grace, grace and free will"],
    where={
        "key_concepts": {"$contains": "Grace"}
    },
    n_results=15
)

# Show by author and work
for metadata, summary in zip(grace_chapters['metadatas'][0], grace_chapters['documents'][0]):
    print(f"{metadata['author_full']} - {metadata['work_full_title']}")
    print(f"  {metadata['name']}")
    print(f"  {summary[:200]}...")
    print(f"  Key terms: {', '.join(metadata.get('key_terms', [])[:3])}")
    print()
```

### Pattern 17: Navigate Document Structure

**Goal:** Browse the hierarchical structure of a work

```python
# "Show me the structure of Augustine's Confessions"

# Get work-level entry
work = author_maps_collection.get(
    ids=["augustine_confessions"]
)

print(f"Work: {work['metadatas'][0]['name']}")
print(f"Children: {len(work['metadatas'][0].get('children', []))} books\n")

# Get all books
for book_id in work['metadatas'][0]['children']:
    book = author_maps_collection.get(ids=[book_id])

    if book['metadatas']:
        print(f"\n{book['metadatas'][0]['name']}")
        print(f"  Concepts: {', '.join(book['metadatas'][0]['key_concepts'][:5])}")
        print(f"  Reading time: {book['metadatas'][0].get('estimated_reading_time', 'unknown')}")

        # Show first few chapters
        children = book['metadatas'][0].get('children', [])
        if children:
            print(f"  Chapters: {len(children)}")
```

### Pattern 18: Find Author's Treatment of a Term

**Goal:** Discover how an author uses distinctive terminology

```python
# "Find where Augustine uses the term 'distension of the soul'"

# First check author maps to find relevant chapters
chapters = author_maps_collection.query(
    query_texts=["distension of the soul"],
    where={
        "$and": [
            {"author": "augustine"},
            {"key_terms": {"$contains": "distension"}}
        ]
    },
    n_results=5
)

print("Chapters using this term:")
for metadata in chapters['metadatas'][0]:
    print(f"  {metadata['name']}")
    print(f"    Terms: {', '.join([t for t in metadata['key_terms'] if 'distension' in t.lower()])}")

# Then get actual passages
if chapters['metadatas'][0]:
    relevant_books = [m.get('book') for m in chapters['metadatas'][0] if 'book' in m]

    passages = collection.query(
        query_texts=["distension of the soul"],
        where={
            "$and": [
                {"author": "augustine"},
                {"book": {"$in": relevant_books}},
                {"terms": {"$contains": "distension"}}
            ]
        },
        n_results=10
    )

    print("\n\nPassages:")
    for metadata, text in zip(passages['metadatas'][0], passages['documents'][0]):
        print(f"{metadata['location']}: \"{text[:200]}...\"")
```

### Pattern 19: Comparative Chapter Analysis

**Goal:** Compare how different authors structure discussions of the same topic

```python
# "How do Augustine and Aquinas structure their discussions of time?"

authors_to_compare = ["augustine", "aquinas"]

for author in authors_to_compare:
    print(f"\n{author.title()}:")

    time_chapters = author_maps_collection.query(
        query_texts=["time, temporal, eternity"],
        where={
            "$and": [
                {"author": author},
                {"key_concepts": {"$contains": "Time"}}
            ]
        },
        n_results=5
    )

    for metadata, summary in zip(time_chapters['metadatas'][0], time_chapters['documents'][0]):
        print(f"\n  {metadata['structure_path']}")
        print(f"  Topics: {', '.join(metadata['key_topics'][:3])}")
        print(f"  Features: {', '.join(metadata.get('distinctive_features', [])[:2])}")
        print(f"  Summary: {summary[:150]}...")
```

### Pattern 20: Efficient "Author Expert" Summoning

**Goal:** Quickly determine if an author should be "at the table" for a topic

```python
def should_summon_author(author: str, topic: str, threshold: float = 0.3):
    """
    Check if author has substantial treatment of a topic
    Returns (should_summon, relevant_chapters, explanation)
    """

    # Query author maps
    chapters = author_maps_collection.query(
        query_texts=[topic],
        where={"author": author},
        n_results=5
    )

    # Check if any chapters are highly relevant
    if not chapters['metadatas'][0]:
        return False, [], f"{author} has no indexed content"

    # Check distances (lower = more relevant)
    distances = chapters.get('distances', [[]])[0]
    if not distances:
        return False, [], f"{author} has no relevant chapters"

    best_distance = min(distances)
    relevance_score = 1 - best_distance

    if relevance_score >= threshold:
        relevant_chapter_names = [m['name'] for m in chapters['metadatas'][0][:3]]
        return True, relevant_chapter_names, f"{author} discusses this in {len(relevant_chapter_names)} chapters (relevance: {relevance_score:.2f})"
    else:
        return False, [], f"{author} has minimal coverage (relevance: {relevance_score:.2f})"


# Use case: "Meeting of minds" on divine simplicity
topic = "divine simplicity, God's attributes, divine nature"
potential_authors = ["augustine", "anselm", "aquinas", "scotus", "ockham"]

print("Summoning authors for 'Divine Simplicity' discussion:\n")

invited_authors = []
for author in potential_authors:
    should_invite, chapters, explanation = should_summon_author(author, topic)

    status = "✓ INVITE" if should_invite else "✗ Skip"
    print(f"{status} {author.title()}: {explanation}")

    if should_invite:
        invited_authors.append(author)
        if chapters:
            for chapter in chapters[:2]:
                print(f"    - {chapter}")

print(f"\n\nFinal table: {', '.join(invited_authors)}")

# Now query chunks from invited authors only
if invited_authors:
    discussion = collection.query(
        query_texts=[topic],
        where={"author": {"$in": invited_authors}},
        n_results=20
    )

    print("\n\nKey passages:")
    for metadata, text in zip(discussion['metadatas'][0][:5], discussion['documents'][0][:5]):
        print(f"{metadata['author_full']}: \"{text[:150]}...\"")
```

---

## Integration: Author Maps + Chunk Embeddings

The full power comes from using both tiers together:

```python
def comprehensive_author_query(author: str, topic: str, max_passages: int = 15):
    """
    Complete workflow using both author maps and chunk embeddings
    """

    print(f"Querying {author} on '{topic}'...\n")

    # Step 1: Get overview from author maps
    print("=== STRUCTURAL OVERVIEW ===")
    chapters = author_maps_collection.query(
        query_texts=[topic],
        where={"author": author},
        n_results=5
    )

    relevant_chapters = []
    for metadata, summary in zip(chapters['metadatas'][0], chapters['documents'][0]):
        print(f"\n{metadata['name']}")
        print(f"  {summary[:200]}...")
        print(f"  Key concepts: {', '.join(metadata['key_concepts'][:4])}")
        relevant_chapters.append(metadata)

    # Step 2: Get specific passages from relevant chapters
    print("\n\n=== SPECIFIC PASSAGES ===")

    if relevant_chapters:
        # Extract book/chapter filters
        book_filters = [m['book'] for m in relevant_chapters if 'book' in m]

        passages = collection.query(
            query_texts=[topic],
            where={
                "$and": [
                    {"author": author},
                    {"book": {"$in": book_filters}} if book_filters else {}
                ]
            },
            n_results=max_passages
        )

        for metadata, text in zip(passages['metadatas'][0], passages['documents'][0]):
            print(f"\n{metadata['location']}")

            # Show discourse elements
            if 'discourse_elements' in metadata:
                elements = json.loads(metadata['discourse_elements'])
                if elements:
                    print(f"  Type: {elements[0]['element']}")

            print(f"  \"{text[:250]}...\"")

    return {
        'chapters': chapters,
        'passages': passages if relevant_chapters else None
    }

# Usage
results = comprehensive_author_query("augustine", "nature of time and eternity")
```

---

**Next Steps:**
- See `embed-source-example.py` for populating chunk embeddings
- See `generate-author-map.py` for creating author maps
- See `AUTHOR-MAP-SCHEMA.md` for complete author map documentation
