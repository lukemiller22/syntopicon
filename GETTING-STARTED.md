# Getting Started with Your Personal Syntopicon

## What You've Built

A system for discovering and mapping great ideas as they appear across authors and works. This is **ground-up, discovery-driven** - ideas emerge from reading, not from pre-defined lists.

## Your First Author

Start with someone you know well or want to study deeply. Good first choices:
- An author you've read multiple works from
- Someone central to your intellectual tradition
- A thinker you're currently studying or teaching

## Step-by-Step Workflow

### 1. Create the Author Folder

```bash
mkdir "authors/[author-name-lowercase]"
```

### 2. Create Author Profile

Copy the template:
```bash
cp "_master/templates/author-claude-template.md" "authors/[author-name]/CLAUDE.md"
```

Fill in:
- Biographical context (era, location, influences)
- Writing style and voice
- Key preoccupations
- Major works (even if not processing all yet)
- Distinctive terminology

### 3. Begin Reading

As you read, watch for places where the author:
- **Defines or explains** a fundamental concept
- **Argues for or against** a position
- **Responds to** other thinkers
- **Explores implications** of an idea
- **Raises questions** about human experience

### 4. Tag Passages

When you find a substantive discussion:

1. **Ask:** What big idea is being discussed here?
   - Is it about truth, beauty, justice, knowledge, virtue, God, nature, human nature, society, time, etc.?

2. **Note:** What specific question/problem is being addressed?
   - This will become a "topic" under that idea

3. **Record:**
   - The idea (or potential idea)
   - The topic (as a question)
   - The location (work, book, chapter, section)
   - Their position briefly
   - A key quote if illuminating

### 5. Create or Update Topic Outlines

**First time encountering an idea:**
1. Create `_master/topic-outlines/[idea-name].md` using the template
2. Add the idea to `_master/master-ideas.md`
3. Create the first topic under that idea
4. Add your author's reference

**Idea already exists:**
1. Open the existing topic outline
2. Find the appropriate topic (or create a new one if needed)
3. Add your author's reference **in chronological order**
4. Note if they're responding to earlier authors

### 6. Update Vocabulary

When you encounter distinctive terminology:
1. Add entry to `_master/inventory-of-terms.md`
2. Show how this author uses the term
3. Compare to other authors (as coverage grows)

## Example Workflow: Processing Augustine's *Confessions*

### 1. Create Author Profile

```
authors/augustine/CLAUDE.md
```

Biographical: 354-430 CE, North Africa, Christian bishop, Neoplatonist influence
Key preoccupations: Sin, grace, memory, time, divine illumination
Writing style: Autobiographical, prayerful, introspective

### 2. Read Book XI (on Time)

**Passage found:** Augustine wrestles with "What is time?"

- **Idea:** TIME (create if doesn't exist)
- **Topic:** "What is the nature of time? How can past/future exist if they aren't present?"
- **Position:** Time is a distension of the soul; only the present truly exists
- **Quote:** "What then is time? If no one asks me, I know; if I wish to explain it to one who asks, I know not."

### 3. Create/Update Topic Outline

If TIME doesn't exist yet:
```
_master/topic-outlines/time.md
```

Add topic:
```markdown
### 1. What is the nature of time?

#### Augustine - *Confessions*, Book XI

Time is neither purely objective nor purely subjective, but a "distension of the soul."
The past exists only in memory, the future only in expectation. Only the present truly
is, yet the present has no duration.

**Key passage:** "What then is time? If no one asks me, I know; if I wish to explain
it to one who asks, I know not."
```

### 4. Update Master Ideas

```markdown
### TIME
**Description:** The nature, measurement, and experience of temporal existence
**Related:** ETERNITY, CHANGE, MEMORY
**Topics:** 1
**Status:** Nascent
**Coverage:** Augustine
```

### 5. Note Distinctive Terms

```markdown
### DISTENSION (of the soul)

**Standard definition:** Augustine's term for the stretching or extension of consciousness
across past, present, and future

**Variations across authors:**
- **Augustine:** *distentio animi* - psychological account of time
- [Others will be added as encountered]
```

## Building Momentum

### First 3-5 Authors
- Focus on major works
- Expect ideas to emerge organically
- Many will overlap with classical concerns (truth, beauty, justice, virtue, knowledge, God)
- Some will be distinctive to your tradition/interests

### After 10 Authors
- Patterns will emerge
- You'll see conversations across centuries
- Topic outlines will gain depth
- Cross-referencing becomes valuable

### After 20+ Authors
- System becomes genuinely useful for research
- You can trace how ideas developed
- You'll discover unexpected connections
- The inventory-of-terms shows linguistic evolution

## Tips for Success

1. **Start small** - One author, one major work, do it well
2. **Don't over-tag** - Only substantive discussions, not every mention
3. **Embrace ambiguity** - Same passage can relate to multiple ideas
4. **Refine iteratively** - First pass is rough; second pass clarifies
5. **Follow your interests** - Process authors you care about
6. **Trust the process** - Ideas will emerge; don't force a predetermined list

## When to Ask Luke

- "Should this be its own idea or a topic under an existing idea?"
- "How granular should topics be?"
- "This author uses completely different vocabulary - how do I map it?"

## When Claude Can Work Autonomously

Give me:
- An author and work to process
- Level of detail desired (skim vs. deep read)
- Any particular ideas you want me to watch for

I'll:
- Read the work
- Create/update author profile
- Tag substantive discussions
- Create/update topic outlines
- Update vocabulary inventory
- Report back on ideas found

---

## Vector Search Integration

Once you have source texts prepared, you can also generate embeddings for semantic search:

1. **Generate author map** (chapter-level summaries):
   ```bash
   python _master/templates/generate-author-map.py --author augustine --work confessions
   ```

2. **Generate chunk embeddings** (paragraph-level):
   ```bash
   python _master/templates/embed-source-example.py --author augustine --work confessions
   ```

This enables "meeting of minds" queries where you can ask specific authors about concepts and get relevant passages with rich discourse analysis.

**See:**
- `MERGED-METADATA-SCHEMA.md` for chunk schema
- `AUTHOR-MAP-SCHEMA.md` for hierarchical retrieval
- `QUERY-PATTERNS.md` for 20 practical query examples

---

## Ready to Start?

Choose your first author and let's begin building your Syntopicon.
