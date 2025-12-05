# Personal Syntopicon

A living map of great ideas across authors and works.

## What This Is

This project creates an **index of ideas** - tracking how fundamental concepts have been discussed, debated, and developed across intellectual history. Inspired by Mortimer Adler's *Syntopicon*, but built from the ground up through discovery rather than predetermined categories.

## Core Principles

- **Topics as discussion sites** - Places where minds meet
- **Ground-up discovery** - Ideas emerge from reading, not imposed top-down
- **Chronological ordering** - Shows intellectual development across time
- **Neutral vocabulary** - Terms that don't privilege any single tradition
- **Dialectical approach** - Highlight disagreements, not just consensus
- **Manual + automated** - Combines manual curation with vector search
- **Hierarchical retrieval** - Two-tier system for efficient queries
- **Iterative refinement** - System improves with use

## Project Structure

```
Syntopicon/
├── README.md (this file)
├── GETTING-STARTED.md (how to begin)
├── ARCHITECTURE.md (system design)
├── _master/
│   ├── CLAUDE.md (detailed instructions for Claude)
│   ├── master-ideas.md (the growing list of great ideas)
│   ├── inventory-of-terms.md (terminology across authors)
│   ├── topic-outlines/ (one file per idea)
│   ├── embeddings/ (ChromaDB vector database)
│   ├── templates/ (embedding scripts + templates)
│   ├── MERGED-METADATA-SCHEMA.md (chunk schema)
│   ├── AUTHOR-MAP-SCHEMA.md (hierarchical retrieval)
│   └── QUERY-PATTERNS.md (20 query examples)
└── authors/
    └── [author-folders]/ (one per author)
        ├── CLAUDE.md (profile: voice, style, ideas, terms)
        ├── author-map.jsonl (chapter summaries + embeddings)
        └── sources/ (work source files)
```

## Quick Start

1. **Read** `GETTING-STARTED.md`
2. **Choose** your first author
3. **Create** author profile using template
4. **Read** and tag substantive discussions of ideas
5. **Build** topic outlines as ideas emerge
6. **Iterate** - refine as understanding grows

## How to Use

### Manual Navigation

**For Finding Discussions:**
"What does [author] say about [idea]?"
→ Check `authors/[author]/CLAUDE.md` for ideas they engage
→ Follow links to topic outlines

**For Tracing Development:**
"How has [idea] been understood across history?"
→ Open `topic-outlines/[idea].md`
→ Read chronologically through topics

**For Vocabulary Mapping:**
"Different authors use different terms - how do they relate?"
→ Check `inventory-of-terms.md`
→ See variations and emphases

### Vector Search ("Meeting of Minds")

**Two-Tier Retrieval:**

1. **Author Maps** (coarse): Find which chapters discuss a topic
2. **Chunk Embeddings** (fine): Get specific passages with discourse analysis

**Example Query:**
```python
# Find what Augustine and Aquinas say about time
query("What is time?", authors=["augustine", "aquinas"])
```

**Capabilities:**
- Semantic search across all authors
- Filter by author, period, discourse elements
- Hierarchical navigation (chapters → passages)
- Rich discourse analysis (161-element framework)

See `QUERY-PATTERNS.md` for 20 practical examples.

## Long-Term Vision

### Phase 1: Foundation (First 5 authors)
- Test structure and templates
- Establish workflow patterns
- Initial ideas emerge (10-20 likely)

### Phase 2: Growth (20-30 authors)
- Rich topic outlines develop
- Cross-referencing becomes valuable
- Patterns and conversations visible

### Phase 3: Maturity (50+ authors)
- Comprehensive coverage of major ideas
- Genuinely useful research tool
- External mind for the great conversation

## Working with Claude

Claude serves as your "team of 90 scholars" (like Adler had).

**Give Claude:**
- An author and work to process
- Level of detail desired
- Any specific ideas to watch for

**Claude will:**
- Create/update author profiles
- Tag substantive discussions
- Build topic outlines
- Update vocabulary inventory
- Report findings

See `_master/CLAUDE.md` for detailed instructions Claude follows.

## Status

**Created:** December 2, 2024
**Authors processed:** 0
**Ideas discovered:** 0
**Topic outlines:** 0

This counter will update as the project grows.

---

**Remember:** This is a marathon, not a sprint. Build gradually, follow your interests, and trust the process. Ideas will emerge.
