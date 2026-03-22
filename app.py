import sys
from ingestion import parse_textbook
from retrieval import ContextPruner

def word_count(text: str) -> int:
    return len(text.split())

def main():
    print("==================================================")
    print(" REMOTE TUTOR: CONTEXT PRUNING DEMONSTRATION")
    print("==================================================")
    print("Loading textbook and initializing vector indices...")
    
    # 1. Ingestion Phase
    chapters = parse_textbook("textbook.txt")
    pruner = ContextPruner(chapters)
    
    total_book_chunks = sum(len(c["chunks"]) for c in chapters)
    
    print(f"[Done] Indexed {len(chapters)} Chapters containing {total_book_chunks} total chunks.")
    print("==================================================\n")
    
    # Test Queries
    queries = [
        "Explain Newton's Second Law and the concept of force.",
        "When did the Western Roman Empire fall and to whom?",
        "What is the function of Mitochondria in cells?"
    ]
    
    for idx, query in enumerate(queries):
        print(f"QUERY {idx+1}: '{query}'")
        
        # ---------------------------------------------------
        # Baseline Approach
        # ---------------------------------------------------
        b_chunks, b_count = pruner.baseline_rag_search(query, top_k=2)
        b_context = " ".join(b_chunks)
        b_tokens = word_count(b_context)
        
        # ---------------------------------------------------
        # Context Pruning Approach
        # ---------------------------------------------------
        p_chunks, p_count, p_chap = pruner.pruned_rag_search(query, top_k=2)
        p_context = " ".join(p_chunks)
        p_tokens = word_count(p_context)
        
        print("\n  [Baseline standard RAG]")
        print(f"  - Searched globally across ALL {b_count} chunks in textbook.")
        print(f"  - Context size sent to LLM API: {b_tokens} words")
        print(f"  - Top hit: '{b_chunks[0] if b_chunks else ''}'")
        
        print("\n  [Context Pruning RAG]")
        print(f"  - Pruned implicitly to Chapter: '{p_chap}'")
        print(f"  - Searched LOCALLY across only {p_count} chunks instead of {b_count}.")
        print(f"  - Context size sent to LLM API: {p_tokens} words")
        print(f"  - Top hit: '{p_chunks[0] if p_chunks else ''}'")
        
        # Savings
        # Note: In a real system, the savings come from not sending irrelevant chunks in the prompt 
        # *or* from embedding API calls. Here, we measure embedding/search space reduction specifically.
        search_reduction = ((b_count - p_count) / b_count) * 100
        
        print(f"\n  >>> CONTEXT PRUNING METRICS:")
        print(f"      Search Space Reduced By: {search_reduction:.1f}%")
        print("--------------------------------------------------\n")


if __name__ == "__main__":
    main()
