# Syntopicon Architecture

## Complete System Overview

This project combines **manual curation** (topic outlines) with **vector search** (embeddings) to create a powerful system for discovering and analyzing how ideas develop across authors.

## Two Complementary Systems

### System 1: Manual Topic Outlines (Curated)
**Location:** `_master/topic-outlines/`

**Purpose:** Hand-selected key passages organized by idea and topic

**Strengths:**
- Expert curation
- Explicit cross-references
- Synthesized commentary
- Shows intellectual development

**Use cases:**
- "What are the major positions on TIME?"
- "Show me the conversation across centuries"
- "How did this idea develop?"

### System 2: Vector Embeddings (Discoverable)
**Location:** `_master/embeddings/syntopicon.db`

**Purpose:** Semantic search across all source texts

**Strengths:**
- Comprehensive coverage
- Natural language queries
- Unexpected connections
- Quick exploration

**Use cases:**
- "Find where Augustine discusses memory"
- "What do Plato, Aristotle, and Aquinas say about virtue?"
- "Meeting of minds: have these 5 authors discuss justice"

## Data Flow

```
Source Texts                Manual Analysis              Vector Search
     │                             │                          │
     ├──────────────┬──────────────┤                          │
     │              │               │                          │
     v              v               v                          v
┌─────────┐   ┌──────────┐   ┌──────────┐            ┌──────────────┐
│ authors/│   │  Topic   │   │ Master   │            │   Embeddings │
│ {name}/ │──▶│ Outlines │──▶│  Ideas   │            │   Database   │
│ sources/│   │          │   │   List   │            │              │
└─────────┘   └──────────┘   └──────────┘            └──────────────┘
     │              │               │                          │
     │              │               │                          │
     └──────────────┴───────────────┴──────────────────────────┘
                              │
                              v
                    ┌──────────────────┐
                    │  Query Interface │
                    │  (Claude + You)  │
                    └──────────────────┘
```

## Folder Structure

```
Syntopicon/
│
├── README.md                          # Project overview
├── GETTING-STARTED.md                 # How to begin
├── ARCHITECTURE.md                    # This file
│
├── _master/                           # Central coordination
│   │
│   ├── CLAUDE.md                      # Instructions for Claude
│   ├── EMBEDDINGS-SCHEMA.md           # Vector DB architecture
│   │
│   ├── master-ideas.md                # Growing list of great ideas
│   ├── inventory-of-terms.md          # Terminology across authors
│   │
│   ├── topic-outlines/                # Manual curation
│   │   ├── truth.md                   # One file per idea
│   │   ├── beauty.md
│   │   ├── time.md
│   │   └── ... (grows to 100-200)
│   │
│   ├── embeddings/                    # Vector search
│   │   └── syntopicon.db              # Central vector database
│   │
│   └── templates/                     # File templates
│       ├── author-claude-template.md
│       ├── topic-outline-template.md
│       └── sources-readme-template.md
│
└── authors/                           # One folder per author
    │
    ├── plato/
    │   ├── CLAUDE.md                  # Author profile
    │   └── sources/
    │       ├── README.md              # Edition/translation notes
    │       ├── republic.md            # Source text
    │       └── symposium.md
    │
    ├── augustine/
    │   ├── CLAUDE.md
    │   └── sources/
    │       ├── README.md
    │       ├── confessions.md
    │       └── city-of-god.md
    │
    └── ... (50-200 authors)
```

## Typical Workflows

### Workflow 1: Processing a New Author

1. **Create author folder**
   ```bash
   mkdir -p "authors/augustine/sources"
   ```

2. **Add source texts**
   - Format as markdown with metadata
   - Note translation/edition
   - Save in `sources/`

3. **Create author profile** (`CLAUDE.md`)
   - Biographical context
   - Writing style
   - Key preoccupations
   - Distinctive terminology

4. **Generate embeddings**
   ```bash
   python scripts/embed_source.py \
     --author augustine \
     --work confessions \
     --output _master/embeddings/syntopicon.db
   ```

5. **Manual reading and tagging**
   - Read carefully
   - Tag substantive discussions
   - Create/update topic outlines
   - Update master ideas list

### Workflow 2: "Meeting of Minds" Query

**You want:** "What do Augustine, Boethius, and Aquinas say about time and eternity?"

**System does:**

1. **Vector search** for relevant passages
   ```python
   passages = query(
       question="time and eternity",
       authors=["augustine", "boethius", "aquinas"],
       max_results=20
   )
   ```

2. **Claude reads** the retrieved passages

3. **Claude synthesizes:**
   - Augustine: Time is distension of the soul; eternity is unchanging present
   - Boethius: Eternity is "complete possession of limitless life"
   - Aquinas: Synthesizes - eternity as God's mode of being vs. time as created measure

4. **Optional:** Claude checks topic outlines for additional context

### Workflow 3: Discovering a New Idea

**Scenario:** You're reading Kierkegaard and notice repeated discussion of "anxiety" or "dread"

1. **Note the passages** in your reading

2. **Check if idea exists:**
   - Search `master-ideas.md` for ANXIETY
   - Not found yet

3. **Check other authors** via vector search:
   ```python
   passages = query(
       question="anxiety dread existential fear",
       authors=ALL,
       max_results=30
   )
   ```

4. **Discover** it appears substantively in:
   - Kierkegaard (obviously)
   - Heidegger (Angst)
   - Pascal (restlessness)
   - Augustine (inquietude)

5. **Formalize the idea:**
   - Add ANXIETY to `master-ideas.md`
   - Create `topic-outlines/anxiety.md`
   - Add cross-references to related ideas (FEAR, SIN, EXISTENTIALISM)

## Query Patterns

### Pattern 1: Single Author Exploration
```
"Show me everywhere Augustine discusses memory"
→ Vector search: author=augustine, concept=memory
→ Returns: ~15 passages ranked by relevance
→ Claude reads and synthesizes
```

### Pattern 2: Cross-Author Comparison
```
"Compare Plato and Aristotle on forms"
→ Vector search: authors=[plato, aristotle], concept=forms
→ Returns: Passages from both in ranked order
→ Claude contrasts their positions
```

### Pattern 3: Historical Development
```
"How did the concept of natural law develop from Stoics to Aquinas?"
→ Vector search: concept=natural law, chronological order
→ Manual check: topic-outlines/natural-law.md
→ Claude traces evolution with key passages
```

### Pattern 4: Meeting of Minds
```
"Bring Augustine, Anselm, and Aquinas to discuss divine simplicity"
→ Vector search: filtered to these 3 authors
→ Returns: Most relevant from each
→ Claude presents as dialogue/debate
```

### Pattern 5: Topic Outline Enhancement
```
"I'm working on topic outline for JUSTICE - find more passages"
→ Vector search: concept=justice, exclude already-tagged
→ Discover: candidate passages not yet in outline
→ Evaluate and add best ones
```

## Integration Points

### Between Manual and Automated

**Vector search informs manual curation:**
- Discover candidate passages for topic outlines
- Find unexpected connections
- Ensure comprehensive coverage

**Manual curation improves vector search:**
- Tag embedded chunks with `ideas_tagged` metadata
- Filter searches by manually identified ideas
- Provide context for interpreting vector results

### Example: Virtuous Cycle

1. **Vector search** finds 50 passages about "time"
2. **Manual review** selects 15 best passages
3. **Topic outline** created with commentary
4. **Embeddings updated** with `ideas_tagged: ["time"]`
5. **Future searches** can filter by tagged idea
6. **New authors** added, vector search finds more passages
7. **Cycle continues**

## Scaling Considerations

### Phase 1: Foundation (1-5 authors)
- Test structure and workflow
- Refine chunking strategy
- Validate query patterns
- Build initial topic outlines (5-10 ideas)

**Embedding size:** ~5,000 chunks

### Phase 2: Growth (10-30 authors)
- Expand coverage across traditions
- Topic outlines mature (20-50 ideas)
- Cross-referencing becomes valuable
- Query optimization needed

**Embedding size:** ~30,000 chunks

### Phase 3: Comprehensive (50-100 authors)
- Broad historical coverage
- Rich topic outlines (100-200 ideas)
- System genuinely useful for research
- Consider distributed architecture

**Embedding size:** ~100,000 chunks

### Phase 4: Mature (100+ authors)
- Near-complete coverage of canon
- Deep interconnections visible
- Primary research tool
- May need vector DB optimization

**Embedding size:** 200,000+ chunks

## Technology Stack

### Core Components

**Vector Database:**
- Primary: Qdrant or ChromaDB
- Backup: FAISS or SQLite with vector extension

**Embedding Model:**
- Primary: OpenAI `text-embedding-3-large`
- Backup: Voyage AI or Cohere

**Query Interface:**
- Python scripts for batch processing
- Claude API for synthesis and analysis
- Optional: Web interface for browsing

**Source Management:**
- Markdown files in git
- Metadata in YAML frontmatter
- Version control for source corrections

### Development Tools

**Recommended:**
```
python >= 3.10
openai >= 1.0.0
qdrant-client >= 1.7.0
# or chromadb >= 0.4.0
anthropic >= 0.7.0  # For Claude API
```

## Success Metrics

### Coverage
- Authors processed
- Works embedded
- Ideas formalized
- Topic outlines created

### Quality
- Query relevance (spot checks)
- Cross-author coherence
- Manual curation depth
- Terminology consistency

### Utility
- Queries per week
- Research questions answered
- Unexpected connections found
- Teaching/writing applications

---

## Quick Reference

**Adding author:** See `GETTING-STARTED.md`

**Embeddings:** See `EMBEDDINGS-SCHEMA.md`

**Claude instructions:** See `_master/CLAUDE.md`

**Templates:** See `_master/templates/`
