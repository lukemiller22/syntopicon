"""
Generate Author Map with Chapter/Section Summaries

Creates hierarchical jsonl file with summaries and embeddings for efficient
structural navigation and coarse-grained retrieval.

Requirements:
  pip install chromadb openai anthropic tiktoken

Usage:
  python generate-author-map.py --author augustine --work confessions
"""

import json
import re
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import anthropic
import chromadb
import openai

# ============================================================================
# CONFIGURATION
# ============================================================================

SYNTOPICON_ROOT = Path("/Users/lukemiller/Dropbox/1. Projects/Syntopicon")
EMBEDDINGS_PATH = SYNTOPICON_ROOT / "_master" / "embeddings"

# API keys (set as environment variables)
OPENAI_API_KEY = "your-openai-key"
ANTHROPIC_API_KEY = "your-anthropic-key"

# Models
EMBEDDING_MODEL = "text-embedding-3-large"
SUMMARY_MODEL = "claude-sonnet-4-20250929"

# ============================================================================
# CLIENTS
# ============================================================================

openai_client = openai.OpenAI(api_key=OPENAI_API_KEY)
claude_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

chroma_client = chromadb.PersistentClient(path=str(EMBEDDINGS_PATH))

# ============================================================================
# STRUCTURE PARSING
# ============================================================================

def parse_markdown_structure(content: str, work: str) -> Dict[str, Any]:
    """
    Parse markdown source file to extract hierarchical structure

    Assumes structure like:
    # Work Title
    ## Book I / Part I
    ### Chapter 1
    #### Section or Subsection
    """

    lines = content.split('\n')

    structure = {
        'work': work,
        'books': []
    }

    current_book = None
    current_chapter = None
    current_section = None

    for line in lines:
        # Skip frontmatter
        if line.strip().startswith('---'):
            continue

        # Detect heading level
        if line.startswith('#'):
            level = len(line) - len(line.lstrip('#'))
            heading_text = line.lstrip('#').strip()

            if level == 1:
                # Work title
                structure['title'] = heading_text

            elif level == 2:
                # Book/Part
                current_book = {
                    'type': 'book',
                    'name': heading_text,
                    'number': extract_number(heading_text),
                    'content': '',
                    'chapters': []
                }
                structure['books'].append(current_book)
                current_chapter = None
                current_section = None

            elif level == 3:
                # Chapter
                if current_book:
                    current_chapter = {
                        'type': 'chapter',
                        'name': heading_text,
                        'number': extract_number(heading_text),
                        'content': '',
                        'sections': []
                    }
                    current_book['chapters'].append(current_chapter)
                    current_section = None

            elif level == 4:
                # Section
                if current_chapter:
                    current_section = {
                        'type': 'section',
                        'name': heading_text,
                        'number': extract_number(heading_text),
                        'content': ''
                    }
                    current_chapter['sections'].append(current_section)

        else:
            # Accumulate content under current structural unit
            if current_section:
                current_section['content'] += line + '\n'
            elif current_chapter:
                current_chapter['content'] += line + '\n'
            elif current_book:
                current_book['content'] += line + '\n'

    return structure


def extract_number(heading: str) -> Optional[str]:
    """Extract number from heading like 'Book XI' or 'Chapter 14'"""
    match = re.search(r'\b(\d+|[IVXLCDM]+)\b', heading)
    if match:
        return match.group(1)
    return None

# ============================================================================
# SUMMARIZATION
# ============================================================================

def summarize_with_claude(
    text: str,
    structure_type: str,
    name: str,
    author: str,
    work: str,
    context: Optional[str] = None
) -> Dict[str, Any]:
    """
    Generate summary with key concepts/topics/terms for a structural unit
    """

    context_prompt = f"\n\nContext: {context}" if context else ""

    prompt = f"""You are creating a structural summary for a Syntopicon project.

SOURCE: {author}'s {work}
SECTION TYPE: {structure_type}
SECTION NAME: {name}{context_prompt}

TEXT:
{text[:8000]}  {"..." if len(text) > 8000 else ""}

Provide a JSON response with:

{{
  "summary": "Substantive 100-300 word summary capturing main arguments, themes, and distinctive moves. Use the author's own terminology where possible.",

  "key_concepts": ["High-level ideas discussed"],
  "key_topics": ["Concept/Topic hierarchical pairs"],
  "key_terms": ["Concept/Distinctive-term pairs from this author"],

  "distinctive_features": [
    "Notable rhetorical moves, paradoxes raised, definitions given, objections addressed"
  ],

  "references": [
    "Other authors or works explicitly mentioned"
  ]
}}

IMPORTANT:
- Summary should be substantive and capture the intellectual content
- Key concepts should map to great ideas (Truth, Justice, Time, God, etc.)
- Key topics should be Concept/Topic format (e.g., "Time/Nature of Time")
- Key terms should preserve the author's distinctive vocabulary
- Distinctive features help identify the type of discourse

Return ONLY valid JSON."""

    response = claude_client.messages.create(
        model=SUMMARY_MODEL,
        max_tokens=1500,
        messages=[{
            "role": "user",
            "content": prompt
        }]
    )

    # Parse JSON from response
    content = response.content[0].text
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
# AUTHOR MAP CONSTRUCTION
# ============================================================================

def build_author_map_entry(
    structure_node: Dict[str, Any],
    author_info: Dict[str, Any],
    work_info: Dict[str, Any],
    parent_id: Optional[str] = None,
    structure_path: str = ""
) -> Dict[str, Any]:
    """
    Build author map entry for a single structural unit
    """

    # Generate ID
    node_type = structure_node['type']
    node_number = structure_node.get('number', '')

    if node_type == 'work':
        node_id = f"{author_info['author']}_{work_info['work']}"
        map_type = 'work'
        book = None
        chapter = None
        section = None
    elif node_type == 'book':
        node_id = f"{author_info['author']}_{work_info['work']}_book_{node_number}"
        map_type = 'book'
        book = node_number
        chapter = None
        section = None
    elif node_type == 'chapter':
        # Extract parent book number from parent_id
        book_num = parent_id.split('_book_')[1] if parent_id else '1'
        node_id = f"{author_info['author']}_{work_info['work']}_{book_num}_ch_{node_number}"
        map_type = 'chapter'
        book = book_num
        chapter = node_number
        section = None
    elif node_type == 'section':
        # Extract parent book and chapter from parent_id
        parts = parent_id.split('_')
        book_num = parts[parts.index('book') + 1] if 'book' in parts else '1'
        chapter_num = parts[parts.index('ch') + 1] if 'ch' in parts else '1'
        node_id = f"{author_info['author']}_{work_info['work']}_{book_num}_{chapter_num}_sec_{node_number}"
        map_type = 'section'
        book = book_num
        chapter = chapter_num
        section = node_number
    else:
        map_type = node_type
        book = chapter = section = None
        node_id = parent_id + "_" + node_type if parent_id else node_type

    # Summarize content
    if structure_node.get('content'):
        summary_data = summarize_with_claude(
            text=structure_node['content'],
            structure_type=node_type,
            name=structure_node['name'],
            author=author_info['author_full'],
            work=work_info['work_full_title'],
            context=structure_path
        )
    else:
        summary_data = {
            "summary": "",
            "key_concepts": [],
            "key_topics": [],
            "key_terms": [],
            "distinctive_features": [],
            "references": []
        }

    # Generate embedding
    embedding = embed_text(summary_data['summary'])

    # Count words for reading time estimate
    word_count = len(structure_node.get('content', '').split())
    reading_time = f"{word_count // 200} minutes" if word_count > 0 else "0 minutes"

    # Build children IDs (will be populated as we process children)
    children_ids = []
    if node_type == 'work' and 'books' in structure_node:
        children_ids = [f"{node_id}_book_{b.get('number', i)}"
                       for i, b in enumerate(structure_node.get('books', []), 1)]
    elif node_type == 'book' and 'chapters' in structure_node:
        children_ids = [f"{node_id}_ch_{c.get('number', i)}"
                       for i, c in enumerate(structure_node.get('chapters', []), 1)]
    elif node_type == 'chapter' and 'sections' in structure_node:
        children_ids = [f"{node_id}_sec_{s.get('number', i)}"
                       for i, s in enumerate(structure_node.get('sections', []), 1)]

    # Build complete entry
    entry = {
        "id": node_id,
        "map_type": map_type,
        "author": author_info["author"],
        "author_full": author_info["author_full"],
        "source": work_info["work"],
        "work_full_title": work_info["work_full_title"],

        "structure": {
            "book": book,
            "chapter": chapter,
            "section": section,
            "name": structure_node['name'],
            "structure_path": structure_path
        },

        "summary": summary_data['summary'],
        "key_concepts": summary_data['key_concepts'],
        "key_topics": summary_data['key_topics'],
        "key_terms": summary_data['key_terms'],
        "distinctive_features": summary_data.get('distinctive_features', []),
        "references": summary_data.get('references', []),

        "word_count": word_count,
        "estimated_reading_time": reading_time,

        "children": children_ids,
        "parent": parent_id,

        "embedding": embedding,
        "embedding_model": EMBEDDING_MODEL,
        "embedding_date": datetime.utcnow().strftime("%Y-%m-%d")
    }

    return entry

# ============================================================================
# RECURSIVE PROCESSING
# ============================================================================

def process_structure_recursively(
    node: Dict[str, Any],
    author_info: Dict[str, Any],
    work_info: Dict[str, Any],
    parent_id: Optional[str] = None,
    structure_path: str = "",
    entries: List[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    """
    Recursively process structure tree and build author map entries
    """

    if entries is None:
        entries = []

    # Build current node's path
    current_path = f"{structure_path} > [[{node['name']}]]" if structure_path else f"[[{node['name']}]]"

    # Build entry for current node
    entry = build_author_map_entry(
        node, author_info, work_info, parent_id, current_path
    )
    entries.append(entry)

    # Process children
    if 'books' in node:
        for book in node['books']:
            process_structure_recursively(
                book, author_info, work_info,
                parent_id=entry['id'],
                structure_path=current_path,
                entries=entries
            )

    if 'chapters' in node:
        for chapter in node['chapters']:
            process_structure_recursively(
                chapter, author_info, work_info,
                parent_id=entry['id'],
                structure_path=current_path,
                entries=entries
            )

    if 'sections' in node:
        for section in node['sections']:
            process_structure_recursively(
                section, author_info, work_info,
                parent_id=entry['id'],
                structure_path=current_path,
                entries=entries
            )

    return entries

# ============================================================================
# STORAGE
# ============================================================================

def save_author_map(entries: List[Dict[str, Any]], author: str, output_path: Path):
    """
    Save author map entries to jsonl file
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w') as f:
        for entry in entries:
            f.write(json.dumps(entry) + '\n')

    print(f"Saved {len(entries)} entries to {output_path}")


def load_to_chromadb(entries: List[Dict[str, Any]], collection_name: str = "syntopicon_author_maps"):
    """
    Load author map entries into ChromaDB
    """

    collection = chroma_client.get_or_create_collection(
        name=collection_name,
        metadata={"description": "Chapter/section summaries for hierarchical retrieval"}
    )

    for entry in entries:
        # Prepare metadata (flatten structure, remove embedding)
        metadata = {
            "author": entry["author"],
            "author_full": entry["author_full"],
            "source": entry["source"],
            "work_full_title": entry["work_full_title"],
            "map_type": entry["map_type"],
            "name": entry["structure"]["name"],
            "structure_path": entry["structure"]["structure_path"],
            "key_concepts": entry["key_concepts"],
            "key_topics": entry["key_topics"],
            "key_terms": entry["key_terms"],
            "word_count": entry["word_count"],
            "has_children": len(entry["children"]) > 0
        }

        # Add book/chapter/section if present
        if entry["structure"]["book"]:
            metadata["book"] = entry["structure"]["book"]
        if entry["structure"]["chapter"]:
            metadata["chapter"] = entry["structure"]["chapter"]
        if entry["structure"]["section"]:
            metadata["section"] = entry["structure"]["section"]

        if entry.get("parent"):
            metadata["parent"] = entry["parent"]

        # Add to collection
        collection.add(
            ids=[entry["id"]],
            embeddings=[entry["embedding"]],
            documents=[entry["summary"]],
            metadatas=[metadata]
        )

    print(f"Loaded {len(entries)} entries into ChromaDB collection '{collection_name}'")

# ============================================================================
# MAIN PIPELINE
# ============================================================================

def generate_author_map(author: str, work: str, source_path: Path):
    """
    Complete pipeline: parse -> summarize -> embed -> store
    """

    print(f"Generating author map for {author}'s {work}...")

    # Load source
    with open(source_path, 'r') as f:
        content = f.read()

    # Parse YAML frontmatter if present
    if content.startswith('---'):
        _, frontmatter, text = content.split('---', 2)
        work_metadata = {}
        for line in frontmatter.strip().split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                work_metadata[key.strip()] = value.strip().strip('"')
    else:
        text = content
        work_metadata = {}

    # Author info (would typically load from author CLAUDE.md)
    author_info = {
        "author": author,
        "author_full": "Augustine of Hippo",  # Would parse from CLAUDE.md
        "period": 400,
        "dates": "354-430",
        "tradition": "patristic"
    }

    # Work info
    work_info = {
        "work": work,
        "work_full_title": work_metadata.get('work', work.title()),
        "original_title": work_metadata.get('original_title', ''),
        "translation": work_metadata.get('translation', 'unknown')
    }

    # Parse structure
    print("Parsing document structure...")
    structure = parse_markdown_structure(text, work)

    # Add work-level node
    work_node = {
        'type': 'work',
        'name': work_info['work_full_title'],
        'content': '',
        'books': structure.get('books', [])
    }

    # Process recursively
    print("Generating summaries and embeddings...")
    entries = process_structure_recursively(
        work_node, author_info, work_info
    )

    # Save to jsonl
    output_path = SYNTOPICON_ROOT / "authors" / author / "author-map.jsonl"
    save_author_map(entries, author, output_path)

    # Load to ChromaDB
    print("Loading to ChromaDB...")
    load_to_chromadb(entries)

    print(f"\nCompleted! Generated {len(entries)} author map entries.")
    print(f"Saved to: {output_path}")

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

    # Generate
    generate_author_map(args.author, args.work, source_path)
