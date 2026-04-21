from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.graph import get_claim_graph

app = FastAPI(
    title="Claim Document Processing Pipeline",
    description="FastAPI + LangGraph pipeline: segregate PDF pages, then extract identity, discharge, and bill data.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/process")
async def process_claim(
    claim_id: str = Form(..., description="Unique claim identifier"),
    file: UploadFile = File(..., description="Claim PDF file"),
):
    """
    Process a PDF claim: classify each page, run specialized extractors on the
    relevant page images only, and return aggregated JSON.
    """
    settings = get_settings()
    if not (settings.redio_llm_api_key or settings.openai_api_key):
        raise HTTPException(
            status_code=503,
            detail="Server is not configured: set REDIO_LLM_API_KEY or OPENAI_API_KEY in .env.",
        )

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Upload a PDF file.")

    pdf_bytes = await file.read()
    if not pdf_bytes:
        raise HTTPException(status_code=400, detail="Empty file.")

    graph = get_claim_graph()
    result = graph.invoke({"claim_id": claim_id, "pdf_bytes": pdf_bytes})
    out = result.get("final_output")
    if out is None:
        raise HTTPException(status_code=500, detail="Pipeline did not produce output.")
    return out
