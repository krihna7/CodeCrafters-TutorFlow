from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uvicorn
import os
import shutil

from ingestion import parse_textbook
from retrieval import ContextPruner
from llm import get_answer, count_tokens, COST_PER_1K_TOKENS

app = FastAPI(title="Remote Tutor API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the Pruner on startup with default textbook
print("Initializing Context Pruner indexing...")
chapters = parse_textbook("textbook.txt")
pruner = ContextPruner(chapters)
global_total_chunks = sum(len(c["chunks"]) for c in chapters)
print(f"Indexed {len(chapters)} Chapters containing {global_total_chunks} chunks.")

class QueryRequest(BaseModel):
    query: str
    grade: Optional[int] = 8

class QueryResponse(BaseModel):
    answer: str
    mode: str
    pruned_chapter: str
    baseline_chunks_searched: int
    pruned_chunks_searched: int
    search_reduction_percentage: float
    baseline_tokens: int
    pruned_tokens: int
    token_savings_percentage: float
    cost_saved_usd: float

def word_count(text: str) -> int:
    return len(text.split())

@app.post("/api/query", response_model=QueryResponse)
def handle_query(request: QueryRequest):
    query = request.query
    grade = request.grade or 8

    # 1. Baseline context (all chunks globally)
    b_chunks, b_count = pruner.baseline_rag_search(query, top_k=3)
    b_context = " ".join(b_chunks)
    b_tokens = count_tokens(b_context)

    # 2. Pruned context (filtered to relevant chapter)
    p_chunks, p_count, p_chap = pruner.pruned_rag_search(query, top_k=3)
    p_context = " ".join(p_chunks)
    p_tokens = count_tokens(p_context)

    # 3. LLM call using pruned context only
    llm_result = get_answer(p_context, query, grade)

    # 4. Compute metrics
    search_reduction = ((b_count - p_count) / b_count * 100) if b_count > 0 else 0
    token_savings = ((b_tokens - p_tokens) / b_tokens * 100) if b_tokens > 0 else 0
    baseline_cost = (b_tokens / 1000) * COST_PER_1K_TOKENS
    pruned_cost = (p_tokens / 1000) * COST_PER_1K_TOKENS
    cost_saved = round(baseline_cost - pruned_cost, 8)

    return QueryResponse(
        answer=llm_result["answer"],
        mode=llm_result["mode"],
        pruned_chapter=p_chap,
        baseline_chunks_searched=b_count,
        pruned_chunks_searched=p_count,
        search_reduction_percentage=round(search_reduction, 1),
        baseline_tokens=b_tokens,
        pruned_tokens=p_tokens,
        token_savings_percentage=round(token_savings, 1),
        cost_saved_usd=cost_saved
    )

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    global pruner
    file_path = os.path.join(".", file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    print(f"Re-initializing Context Pruner with new file: {file.filename}...")
    chapters = parse_textbook(file_path)
    pruner = ContextPruner(chapters)

    total_chunks = sum(len(c["chunks"]) for c in chapters)
    return {
        "message": f"Successfully ingested {file.filename}",
        "chapters": len(chapters),
        "chunks": total_chunks
    }

# Mount the frontend static files
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
