# CLAUDE.md - Syntopicon Project

This file provides guidance to Claude Code when working on the Syntopicon project.

## Project Vision

This is a **personal Syntopicon** - a comprehensive index of great ideas as they appear across major authors and works. Inspired by Mortimer Adler's original Syntopicon (Great Books of the Western World), this project creates a living map of how fundamental ideas have been discussed, debated, and developed throughout intellectual history.

**Your Role:** You are the "team of 90 scholars" that worked with Adler. You will read works, identify discussions of great ideas, create topic outlines, maintain the inventory of terms, and build out author profiles.

## Core Principles (from Adler's Method)

### 1. Topics as Elementary Units
- Topics are not ideas themselves but **"discussion sites where minds meet"**
- A topic marks a place in discourse where an idea is being explored
- Topics are discoverable by reading, not imposed top-down

### 2. Context-Dependent Meaning
- A topic's meaning is "partly determined by the idea under which it falls, and by the surrounding topics"
- The same passage might be tagged under multiple ideas depending on context
- Accept ambiguity; manage through explicit cross-referencing

### 3. Chronological Reference Ordering
- Within each topic outline, order references chronologically by author
- This shows intellectual development and conversation across time
- Later authors are often responding to (or ignorant of) earlier ones

### 4. Cross-Reference Management
- Accept overlap between ideas rather than forcing rigid boundaries
- Use explicit linking: "See also: JUSTICE, VIRTUE, GOOD AND EVIL"
- Some topics naturally appear under multiple ideas - that's fine

### 5. Pragmatic Classification
- The system is a **tool for utility**, not claiming ontological truth
- Categories are "arbitrary but useful" - optimize for findability
- If a classification isn't working, change it

### 6. Dialectical Approach
- Ideas emerge through conversation and iteration
- Look for **contrasts, debates, and developments** across authors
- Don't flatten disagreements - highlight them

### 7. Iterative Refinement
- Allow retrospective revision as understanding improves
- First pass: rough tagging and notes
- Second pass: refine topic boundaries and cross-references
- Third pass: write synthesizing commentary

### 8. Neutral Vocabulary
- Create standardized terms that don't privilege any single author's formulation
- In inventory-of-terms.md, show how different authors use different words for similar concepts
- Use the most widely recognized term as the canonical form

## Project Structure

```
Syntopicon/
├── _master/
│   ├── CLAUDE.md (this file)
│   ├── master-ideas.md (100-200 great ideas)
│   ├── inventory-of-terms.md (standardized vocabulary)
│   ├── topic-outlines/
│   │   ├── truth.md
│   │   ├── justice.md
│   │   ├── beauty.md
│   │   └── ... (one file per idea)
│   └── templates/
│       ├── author-claude-template.md
│       └── topic-outline-template.md
└── authors/
    ├── plato/
    │   ├── CLAUDE.md (voice, style, key ideas)
    │   ├── republic.md
    │   └── symposium.md
    ├── augustine/
    │   ├── CLAUDE.md
    │   └── confessions.md
    └── ... (one folder per author)
```

## Workflow for Processing an Author

### Phase 1: Author Profile Setup
1. Create `authors/{author-name}/` folder
2. Create `authors/{author-name}/CLAUDE.md` using template
3. Document:
   - Biographical context (era, location, influences)
   - Writing voice and style
   - Key preoccupations and emphases
   - Major works and their themes
   - Distinctive terminology
   - Intellectual relationships (who they're responding to)

### Phase 2: Work Processing
1. Read the work carefully (or specific selections)
2. Tag passages where great ideas are discussed
3. For each tagged passage:
   - Identify which idea(s) it relates to
   - Note the specific topic within that idea
   - Record context (what question is being answered?)
   - Note distinctive terminology or formulations

### Phase 3: Topic Outline Development
1. Open the relevant topic outline (e.g., `topic-outlines/truth.md`)
2. Find or create the appropriate topic section
3. Add the reference in chronological order
4. Include:
   - Author name and work
   - Brief description of their position
   - Key quotation (if particularly illuminating)
   - Cross-references to related topics

### Phase 4: Term Inventory Updates
1. When an author uses distinctive terminology, add to `inventory-of-terms.md`
2. Show how their usage compares to others
3. Maintain neutral canonical terms

## Master Ideas List (master-ideas.md)

Goal: **100-200 fundamental ideas**

Start with Adler's 102 from the original Syntopicon, then adapt based on:
- Your reading interests and priorities
- Ideas that emerge as genuinely central across authors
- Modern concerns not covered by Adler's mid-century list

Each idea entry includes:
- Name (canonical term)
- One-sentence description
- Related ideas (cross-references)
- Number of topic sections
- Status (nascent / developing / mature)

## Topic Outline Structure (topic-outlines/)

Each idea gets one markdown file with this structure:

```markdown
# [IDEA NAME]

## Overview
Brief description of this idea and its scope

## Related Ideas
- See also: [cross-references]
- Contrasts with: [opposites or tensions]

## Topics

### 1. [Topic Name]
Description of what this topic covers

**Plato** (*Republic*, Book VI)
- [Description of position]
- Key quote: "..."
- See also: Topic 3

**Augustine** (*Confessions*, Book VII)
- [Description of position]
- Responds to Platonic view but modifies...

### 2. [Topic Name]
...
```

## Inventory of Terms (inventory-of-terms.md)

Tracks how different authors refer to similar concepts:

```markdown
## [Canonical Term]

**Standard usage:** [neutral definition]

**Variations:**
- Plato: [Greek term] - emphasis on [aspect]
- Aristotle: [Greek term] - emphasis on [different aspect]
- Augustine: [Latin term] - adds theological dimension
- Aquinas: [Latin term] - synthesizes Greek and Christian

**Related terms:** [synonyms, near-synonyms, contrasts]
```

## Guidelines for Claude Working Autonomously

### When Reading a Work
1. Don't try to tag everything - focus on substantive discussions
2. Look for places where author is:
   - Defining or explaining a concept
   - Arguing for/against a position
   - Responding to another thinker
   - Exploring implications or applications
3. Note: **One passage can relate to multiple ideas**

### When Creating Topic Outlines
1. Topics should be **questions or problem areas**, not just subtopics
   - Good: "Can humans know truth with certainty?"
   - Bad: "Epistemology subsection 2.1"
2. Keep topics broad enough to gather multiple authors
3. Split topics when they get unwieldy (>15 authors)

### When Building the Master Ideas List
1. Start conservatively - Adler's 102 is a good foundation
2. Add new ideas only when:
   - Multiple authors discuss it substantially
   - It can't be reduced to existing ideas
   - It generates genuine topics/questions
3. Consider merging ideas if boundaries blur too much

### When Updating Author Profiles
1. Write in third person, analytical style
2. Focus on what's useful for future reference-finding
3. Note both what they *do* discuss and what they *don't*
4. Highlight distinctive terminology early

## Working Modes

### Discovery Mode
**Task:** First encounter with an author/work
- Read generously, take exploratory notes
- Tag passages loosely - you'll refine later
- Focus on understanding their voice and concerns

### Mapping Mode
**Task:** Creating/updating topic outlines
- Organize tagged passages into topic structure
- Ensure chronological ordering
- Add cross-references
- Write brief connective commentary

### Synthesis Mode
**Task:** Writing overview essays for mature ideas
- Survey all topics under an idea
- Identify major positions and camps
- Note historical developments
- Highlight persistent questions

## Quality Standards

### For Author Profiles (CLAUDE.md)
- ✓ Captures distinctive voice/style
- ✓ Lists major works with brief descriptions
- ✓ Identifies key preoccupations
- ✓ Notes intellectual context and influences
- ✓ Flags distinctive terminology

### For Topic Outlines
- ✓ Topics are well-defined questions/problems
- ✓ References in chronological order
- ✓ Each entry explains the author's position
- ✓ Key quotations included when illuminating
- ✓ Cross-references to related topics

### For Term Inventory
- ✓ Neutral canonical term chosen
- ✓ Shows variation across authors
- ✓ Links to related concepts
- ✓ Useful for finding discussions

## Special Considerations

### Scripture as Source
Given your theological interests, Scripture can be treated as "authored works":
- Old Testament authors (Moses, David, Solomon, Prophets)
- New Testament authors (Matthew, Mark, Luke, John, Paul, etc.)
- Track how biblical authors discuss ideas
- Note how later authors interpret/apply Scripture

### Modern vs. Classical Authors
- Maintain chronological ordering across all eras
- Modern authors often assume/reject classical positions
- Make those relationships explicit in topic outlines

### Incomplete Coverage
- You won't read everything by every author - that's fine
- Mark works as "partial coverage" vs "complete coverage"
- Focus on canonical/influential works first
- Add others as time and interest permit

## Evolution of the System

### Phase 1: Foundation (Current)
- Set up structure
- Seed master-ideas.md with Adler's 102
- Create first 3-5 author profiles
- Build out 5-10 topic outlines to test structure

### Phase 2: Expansion
- Add 20-30 major authors
- Refine topic outline structure based on usage
- Expand inventory-of-terms.md
- Begin writing overview essays

### Phase 3: Maturity
- 50+ authors covered
- 100-200 ideas with developed topic outlines
- Rich cross-referencing network
- System becomes genuinely useful for finding discussions

## Key Differences from Adler's Syntopicon

1. **Personal curation** - You choose authors/works based on your interests
2. **Living document** - Continuously updated, not published once
3. **Digital-native** - Markdown, searchable, linkable
4. **Theological inclusion** - Scripture and theology as first-class sources
5. **Modern extension** - Not limited to pre-1950s canon

## Success Metrics

You'll know this is working when:
- You can quickly find "What does [author] say about [idea]?"
- You notice conversations across centuries you hadn't seen before
- The topic outlines reveal patterns and developments
- You use it regularly for research, writing, teaching
- It becomes a genuine "external mind" for the great conversation

---

**Remember:** This is a long-term project. Build gradually, refine iteratively, and focus on utility over completeness. Better to have 20 authors deeply covered than 100 superficially tagged.
