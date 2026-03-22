import re
import os
import fitz # PyMuPDF
from typing import List, Dict

def parse_pdf(filepath: str, pages_per_chapter: int = 5) -> List[Dict]:
    """
    Parses a PDF file. Groups every `pages_per_chapter` pages into a 'Virtual Chapter'
    to maintain the hierarchical Context Pruning structure.
    """
    chapters = []
    doc = fitz.open(filepath)
    
    current_chapter_title = "Chapter 1"
    current_chunks = []
    chapter_idx = 1
    
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text = page.get_text("text").strip()
        
        if text:
            # Clean up arbitrary PDF line breaks
            text = re.sub(r'\s+', ' ', text).strip()
            words = text.split()
            
            # Sliding window: 75 words per chunk, 15 words overlap
            window_size = 75
            overlap = 15
            for i in range(0, len(words), window_size - overlap):
                chunk_words = words[i:i + window_size]
                current_chunks.append(" ".join(chunk_words))
                if i + window_size >= len(words):
                    break
            
        # Every N pages, finalize the virtual chapter
        if (page_num + 1) % pages_per_chapter == 0 or page_num == len(doc) - 1:
            if current_chunks:
                title = f"Section {chapter_idx}: Pages {page_num - pages_per_chapter + 2}-{page_num + 1}"
                if page_num == len(doc) - 1 and (page_num + 1) % pages_per_chapter != 0:
                     title = f"Section {chapter_idx}: Pages {page_num - (page_num % pages_per_chapter) + 1}-{page_num + 1}"
                
                chapters.append({
                    "title": title,
                    "summary": title + " " + " ".join(current_chunks[:5]),
                    "chunks": current_chunks
                })
            current_chunks = []
            chapter_idx += 1
            
    return chapters

def parse_textbook(filepath: str) -> List[Dict]:
    """
    Ingests textbook. Routes to PDF parser or text parser.
    """
    ext = os.path.splitext(filepath)[1].lower()
    if ext == '.pdf':
        return parse_pdf(filepath)
        
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split by CHAPTER keyword
    chapter_blocks = re.split(r'(?m)^CHAPTER ', content)
    
    chapters = []
    for block in chapter_blocks:
        block = block.strip()
        if not block:
            continue
            
        lines = block.split('\n')
        # First line is chapter title (e.g., "1: Physics and Motion")
        title = "Chapter " + lines[0].strip()
        body = '\n'.join(lines[1:]).strip()
        
        # Split body into chunks (here we just use sentences/paragraphs for simplicity)
        chunks = [chunk.strip() for chunk in body.split('.') if chunk.strip()]
        
        chapters.append({
            "title": title,
            "summary": title + " " + " ".join(chunks[:5]),  # Summary: title + first 5 lines for better routing context
            "chunks": chunks
        })
        
    return chapters

if __name__ == "__main__":
    chapters = parse_textbook("textbook.txt")
    for i, c in enumerate(chapters):
        print(f"[{i}] {c['title']} - {len(c['chunks'])} chunks")
