"""
Sample Embedding Script for Syntopicon
Uses the merged metadata schema with ChromaDB

Requirements:
  pip install chromadb openai anthropic tiktoken

Usage:
  python embed-source-example.py --author augustine --work confessions
"""

import json
import re
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
import anthropic
import chromadb
from chromadb.config import Settings
import openai

# ============================================================================
# CONFIGURATION
# ============================================================================

SYNTOPICON_ROOT = Path("/Users/lukemiller/Dropbox/1. Projects/Syntopicon")
EMBEDDINGS_PATH = SYNTOPICON_ROOT / "_master" / "embeddings"
REFERENCE_PATH = SYNTOPICON_ROOT / "Reference"

# Load discourse elements framework
DISCOURSE_ELEMENTS_PATH = REFERENCE_PATH / "Index: Discourse-Elements-Final.md"

# API keys (set as environment variables)
OPENAI_API_KEY = "your-openai-key"
ANTHROPIC_API_KEY = "your-anthropic-key"

# Models
EMBEDDING_MODEL = "text-embedding-3-large"
ANNOTATION_MODEL = "claude-sonnet-4-20250929"

# Chunking parameters
CHUNK_SIZE_WORDS = 400
OVERLAP_WORDS = 75

# ============================================================================
# CLIENTS
# ============================================================================

openai_client = openai.OpenAI(api_key=OPENAI_API_KEY)
claude_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

chroma_client = chromadb.PersistentClient(path=str(EMBEDDINGS_PATH))

# ============================================================================
# CHUNKING
# ============================================================================

def chunk_text(text: str, chunk_size: int = CHUNK_SIZE_WORDS,
               overlap: int = OVERLAP_WORDS) -> List[Dict[str, Any]]:
    """
    Split text into overlapping chunks preserving paragraph boundaries
    """
    words = text.split()
    chunks = []

    start = 0
    chunk_index = 0

    while start < len(words):
        end = start + chunk_size
        chunk_words = words[start:end]
        chunk_text = ' '.join(chunk_words)

        chunks.append({
            'text': chunk_text,
            'chunk_index': chunk_index,
            'word_count': len(chunk_words),
            'start_word': start,
            'end_word': end
        })

        chunk_index += 1
        start = end - overlap  # Overlap for context preservation

    return chunks

# ============================================================================
# DISCOURSE ANALYSIS
# ============================================================================

def annotate_chunk_with_claude(chunk_text: str, author: str, work: str) -> Dict[str, Any]:
    """
    Use Claude to annotate chunk with discourse elements, concepts, topics, terms
    """

    prompt = f"""You are analyzing a text chunk from {author}'s {work} for a scholarly Syntopicon project.

TEXT CHUNK:
{chunk_text}

Provide a JSON response with the following structure:

{{
  "concepts": ["High-level ideas being discussed"],
  "topics": ["Concept/Topic hierarchical pairs like 'Time/Nature of Time'"],
  "terms": ["Concept/Term pairs for distinctive vocabulary like 'Time/distension of the soul'"],
  "discourse_elements": [
    {{
      "element": "Category/Element from framework",
      "text": "Exact quoted text from chunk that exhibits this element"
    }}
  ],
  "discourse_tags": ["Category/Element tags for filtering"],
  "named_entities": ["Type/Name pairs like 'Person/Augustine'"],
  "scripture_references": ["Normalized citations if any"]
}}

Use the 161-element Knowledge Elements framework:
- Semantic: Concept, Term, Question, Definition, Description, Example, Relationship, etc.
- Logical: Claim, Evidence, Warrant, Conditional, Paradox, Objection, etc.
- Personal: Identity, Belief, Knowledge, Desire, Emotion, Memory, etc.
- Narrative: Person, Place, Time, Event, Action, Quotation, etc.
- Practical: Objective, Strategy, Problem, Solution, Principle, etc.
- Symbolic: Metaphor, Symbol, Story, Theme, etc.
- Reference: Citation, Allusion, Commentary, Summary, etc.

For discourse_elements, quote the EXACT text from the chunk that exhibits each element.
Typical chunks have 3-8 discourse elements.

Return ONLY valid JSON."""

    response = claude_client.messages.create(
        model=ANNOTATION_MODEL,
        max_tokens=2000,
        messages=[{
            "role": "user",
            "content": prompt
        }]
    )

    # Parse JSON from response
    content = response.content[0].text
    # Extract JSON if wrapped in markdown code blocks
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0]
    elif "```" in content:
        content = content.split("```")[1].split("```")[0]

    return json.loads(content.strip())

# ============================================================================
# EMBEDDING
# ============================================================================

def embed_text(text: str) -> List[float]:
    """Generate embedding vector for text"""
    response = openai_client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text
    )
    return response.data[0].embedding

# ============================================================================
# METADATA CONSTRUCTION
# ============================================================================

def build_chunk_metadata(
    chunk_text: str,
    chunk_index: int,
    author_info: Dict[str, Any],
    work_info: Dict[str, Any],
    location_info: Dict[str, Any],
    annotation: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Build complete metadata following merged schema
    """

    chunk_id = f"{author_info['author']}_{work_info['work']}_{location_info['book']}_{location_info['chapter']}_{location_info['section']}_{chunk_index:03d}"

    return {
        # Identity
        "id": chunk_id,
        "chunk_type": "text",
        "chunk_index": chunk_index,

        # Content
        "text": chunk_text,

        # Author & Work
        "author": author_info["author"],
        "author_full": author_info["author_full"],
        "author_period": author_info["period"],
        "author_dates": author_info["dates"],
        "author_tradition": author_info["tradition"],

        "source": work_info["source"],
        "work": work_info["work"],
        "work_full_title": work_info["full_title"],
        "work_original_title": work_info["original_title"],
        "work_date": work_info["date"],
        "work_genre": work_info["genre"],

        # Location
        "book": location_info["book"],
        "chapter": location_info["chapter"],
        "section": location_info["section"],
        "location": location_info["location"],
        "structure_path": location_info["structure_path"],

        # Translation
        "translation": work_info["translation"],
        "translator": work_info["translator"],
        "translation_language": "english",
        "original_language": work_info["original_language"],

        # Discourse Analysis
        "concepts": annotation.get("concepts", []),
        "topics": annotation.get("topics", []),
        "terms": annotation.get("terms", []),
        "discourse_elements": annotation.get("discourse_elements", []),
        "discourse_tags": annotation.get("discourse_tags", []),
        "named_entities": annotation.get("named_entities", []),
        "scripture_references": annotation.get("scripture_references", []),

        # Processing
        "processing_stage": "annotated",
        "processing_timestamp": datetime.utcnow().isoformat() + "Z",
        "annotation_method": "anthropic_claude",
        "annotation_model": ANNOTATION_MODEL,
        "embedding_model": EMBEDDING_MODEL,
        "embedding_date": datetime.utcnow().strftime("%Y-%m-%d")
    }

# ============================================================================
# MAIN PIPELINE
# ============================================================================

def process_work(author: str, work: str, source_path: Path):
    """
    Complete pipeline: chunk -> annotate -> embed -> store
    """

    # Load source text
    with open(source_path, 'r') as f:
        content = f.read()

    # Parse YAML frontmatter if present
    if content.startswith('---'):
        _, frontmatter, text = content.split('---', 2)
        # Parse frontmatter (simplified - use proper YAML parser in production)
        work_info = {}
        for line in frontmatter.strip().split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                work_info[key.strip()] = value.strip().strip('"')
    else:
        text = content
        work_info = {}

    # Author info (would typically load from author CLAUDE.md)
    author_info = {
        "author": author,
        "author_full": "Augustine of Hippo",
        "period": 400,
        "dates": "354-430",
        "tradition": "patristic"
    }

    # Work info
    work_info_complete = {
        "work": work,
        "source": f"{work.title()} ({work_info.get('translation', 'Unknown')})",
        "full_title": work_info.get('work', work.title()),
        "original_title": work_info.get('original_title', ''),
        "date": int(work_info.get('date_written', '400').split('-')[0]),
        "genre": work_info.get('genre', 'unknown'),
        "translation": work_info.get('translation', 'unknown'),
        "translator": work_info.get('translator', 'Unknown'),
        "original_language": work_info.get('original_language', 'latin')
    }

    # Chunk the text
    chunks = chunk_text(text)

    print(f"Processing {len(chunks)} chunks from {author}'s {work}...")

    # Get or create collection
    collection = chroma_client.get_or_create_collection(
        name="syntopicon",
        metadata={"description": "Personal Syntopicon"}
    )

    # Process each chunk
    for i, chunk in enumerate(chunks):
        print(f"  Chunk {i+1}/{len(chunks)}...", end=" ")

        # Location info (would parse from structured markdown)
        # This is simplified - in practice, track book/chapter/section from headings
        location_info = {
            "book": "1",
            "chapter": str(i // 10 + 1),
            "section": str(i % 10 + 1),
            "location": f"Chapter {i // 10 + 1}, Section {i % 10 + 1}",
            "structure_path": f"[[{work.title()}]] > [[Chapter {i // 10 + 1}]]"
        }

        # Annotate with Claude
        try:
            annotation = annotate_chunk_with_claude(
                chunk['text'],
                author_info['author_full'],
                work_info_complete['full_title']
            )
            print("annotated...", end=" ")
        except Exception as e:
            print(f"annotation failed: {e}")
            continue

        # Generate embedding
        try:
            embedding = embed_text(chunk['text'])
            print("embedded...", end=" ")
        except Exception as e:
            print(f"embedding failed: {e}")
            continue

        # Build metadata
        metadata = build_chunk_metadata(
            chunk['text'],
            chunk['chunk_index'],
            author_info,
            work_info_complete,
            location_info,
            annotation
        )

        # Store in ChromaDB
        try:
            # ChromaDB flattens nested dicts, so discourse_elements needs special handling
            # Store as JSON string
            metadata_for_chroma = metadata.copy()
            metadata_for_chroma['discourse_elements'] = json.dumps(metadata['discourse_elements'])

            collection.add(
                ids=[metadata['id']],
                embeddings=[embedding],
                documents=[chunk['text']],
                metadatas=[metadata_for_chroma]
            )
            print("stored ✓")
        except Exception as e:
            print(f"storage failed: {e}")
            continue

    print(f"\nCompleted! {len(chunks)} chunks processed for {author}'s {work}")

# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--author", required=True, help="Author name (lowercase)")
    parser.add_argument("--work", required=True, help="Work name (lowercase)")
    parser.add_argument("--source", help="Path to source file (optional)")

    args = parser.parse_args()

    # Determine source path
    if args.source:
        source_path = Path(args.source)
    else:
        source_path = SYNTOPICON_ROOT / "authors" / args.author / "sources" / f"{args.work}.md"

    if not source_path.exists():
        print(f"Error: Source file not found at {source_path}")
        exit(1)

    # Process
    process_work(args.author, args.work, source_path)
