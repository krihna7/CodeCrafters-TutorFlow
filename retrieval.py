from typing import List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class ContextPruner:
    """
    Simulates Context Pruning for the Remote Tutor System.
    Instead of expensive LLM embedding calls, it uses fast local TF-IDF matrices
    to prune irrelevant chapters, saving computation time and cost.
    """
    def __init__(self, chapters: List[dict]):
        self.chapters = chapters
        
        # 1. Build the Chapter Index (High-Level Pointers)
        self.chapter_summaries = [c["summary"] for c in chapters]
        self.chapter_vectorizer = TfidfVectorizer(stop_words='english')
        self.chapter_matrix = self.chapter_vectorizer.fit_transform(self.chapter_summaries)
        
        # 2. Build individual Chunk Indices per Chapter
        self.chunk_vectorizers = []
        self.chunk_matrices = []
        
        for chapter in chapters:
            vec = TfidfVectorizer(stop_words='english')
            if chapter["chunks"]:
                mat = vec.fit_transform(chapter["chunks"])
            else:
                mat = None
            self.chunk_vectorizers.append(vec)
            self.chunk_matrices.append(mat)
            

    def _get_top_k(self, query: str, vectorizer, matrix, texts, k: int) -> List[str]:
        if matrix is None or len(texts) == 0:
            return []
        query_vec = vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, matrix).flatten()
        
        # Sort indices by descending similarity
        top_indices = similarities.argsort()[-k:][::-1]
        
        # Filter out zero-similarity results
        results = [texts[i] for i in top_indices if similarities[i] > 0]
        return results

    def baseline_rag_search(self, query: str, top_k: int = 5) -> Tuple[List[str], int]:
        """
        Simulates standard RAG: creating an index of EVERY single chunk in the book
        and searching all of them globally.
        Returns top chunks and the number of chunks searched (for cost metrics).
        """
        all_chunks = []
        for c in self.chapters:
            all_chunks.extend(c["chunks"])
            
        global_vec = TfidfVectorizer(stop_words='english')
        global_mat = global_vec.fit_transform(all_chunks)
        
        chunks = self._get_top_k(query, global_vec, global_mat, all_chunks, top_k)
        return chunks, len(all_chunks)

    def pruned_rag_search(self, query: str, top_k: int = 5) -> Tuple[List[str], int, str]:
        """
        Context Pruning approach:
        1. Query chapter summaries to find the SINGLE most relevant chapter.
        2. Query chunks ONLY within that specific chapter.
        Returns top chunks, the number of chunks searched (reduced footprint), and pruned chapter title.
        """
        # Step 1: Route to correct chapter (Pruning)
        query_vec_ch = self.chapter_vectorizer.transform([query])
        similarities_ch = cosine_similarity(query_vec_ch, self.chapter_matrix).flatten()
        
        best_chapter_idx = similarities_ch.argmax()
        
        if similarities_ch[best_chapter_idx] == 0:
             return [], 0, "None"
             
        best_chapter = self.chapters[best_chapter_idx]
        
        # Step 2: Search only within the pruned chunk index
        vec_chunks = self.chunk_vectorizers[best_chapter_idx]
        mat_chunks = self.chunk_matrices[best_chapter_idx]
        
        chunks = self._get_top_k(query, vec_chunks, mat_chunks, best_chapter["chunks"], top_k)
        
        return chunks, len(best_chapter["chunks"]), best_chapter["title"]
