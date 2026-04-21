# Claim Document Processing Pipeline

FastAPI + LangGraph service that processes insurance claim PDFs — classifies every page with an AI segregator and runs three specialized extraction agents in parallel to return structured JSON.

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2+-0a0a0a)](https://www.langchain.com/langgraph)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python)](https://python.org)

---

## What it does

Upload any insurance claim PDF to `POST /api/process`. The pipeline:

1. **Extracts text** from every page (works on text-selectable PDFs instantly; falls back to vision for scanned/image PDFs)
2. **Segregator Agent** — LLM classifies each page into one of 9 document types
3. **Three extraction agents** run **in parallel**, each receiving *only the pages assigned to it*:
   - **ID Agent** → patient name, DOB, gender, ID numbers, address, policy details  
   - **Discharge Summary Agent** → diagnoses, admission/discharge dates, physician, hospital, procedures  
   - **Itemized Bill Agent** → every line item with quantity, unit price, amount, subtotal, taxes, grand total  
4. **Aggregator** merges all results into one clean JSON response

## LangGraph workflow

```mermaid
flowchart TD
  START([START]) --> S["Segregator Agent\n(classifies pages into 9 doc types)"]
  S --> ID["ID Agent\n(identity_document pages only)"]
  S --> D["Discharge Summary Agent\n(discharge_summary pages only)"]
  S --> I["Itemized Bill Agent\n(itemized_bill pages only)"]
  ID --> A[Aggregator]
  D --> A
  I --> A
  A --> END([END])
```

The three extraction agents run **in parallel** (LangGraph fan-out). Each agent receives **only its classified page content** — never the whole PDF.

## Page types the segregator classifies

| Type | Description |
|------|-------------|
| `claim_forms` | Health insurance claim form |
| `cheque_or_bank_details` | Bank transfer / cheque / payment auth |
| `identity_document` | Driving licence, passport, member ID |
| `discharge_summary` | Hospital discharge notes |
| `prescription` | Doctor's prescription |
| `investigation_report` | Lab results, blood tests, imaging reports |
| `cash_receipt` | Official payment receipts |
| `itemized_bill` | Itemized hospital/pharmacy bill |
| `other` | Everything else |

## API

### `GET /health`
```json
{"status": "ok"}
```

### `POST /api/process`
| Field | Type | Description |
|-------|------|-------------|
| `claim_id` | string (form) | Unique claim identifier |
| `file` | PDF (form) | Insurance claim PDF |

**Example:**
```bash
curl -X POST "http://localhost:8000/api/process" \
  -F "claim_id=CLAIM-001" \
  -F "file=@final_image_protected.pdf"
```

**Sample response:**
```json
{
  "claim_id": "CLAIM-001",
  "page_classifications": {
    "0": "claim_forms",
    "1": "cheque_or_bank_details",
    "2": "identity_document",
    "3": "discharge_summary",
    "4": "prescription",
    "5": "investigation_report",
    "6": "cash_receipt",
    "7": "itemized_bill",
    "8": "other"
  },
  "classification_summary": {
    "claim_forms": 1,
    "identity_document": 1,
    "discharge_summary": 1,
    "itemized_bill": 1,
    "other": 5
  },
  "identity": {
    "pages_processed": [2],
    "data": {
      "patient_name": "JOHN MICHAEL SMITH",
      "date_of_birth": "15-MAR-1985",
      "gender": "M",
      "id_numbers": [
        {"type": "driver_license", "value": "ID-987-654-321"},
        {"type": "passport", "value": "US-P-8834521-A"}
      ],
      "address": "456 Oak Street, Apt 12B, Springfield, IL 62701",
      "policy_number": null,
      "insurer_name": null,
      "raw_notes": null
    }
  },
  "discharge_summary": {
    "pages_processed": [3],
    "data": {
      "diagnoses": ["Community Acquired Pneumonia (CAP) [J18.9]"],
      "admission_date": "2025-01-20",
      "discharge_date": "2025-01-25",
      "attending_physician": "Dr. Sarah Johnson, MD",
      "department": "Internal Medicine – Respiratory Ward",
      "hospital_name": "City Medical Center",
      "procedures": [],
      "raw_notes": "Patient admitted with fever, cough and SOB..."
    }
  },
  "itemized_bill": {
    "pages_processed": [7],
    "data": {
      "line_items": [
        {"description": "Room – Semi-Private (5 days)", "quantity": 5, "unit_price": 200.0, "amount": 1000.0, "category": "Hospital Charges"},
        {"description": "Emergency Room Services", "quantity": 1, "unit_price": 500.0, "amount": 500.0, "category": "Hospital Charges"}
      ],
      "subtotal": 6113.00,
      "taxes": 305.65,
      "discounts": null,
      "grand_total": 6418.65,
      "currency": "USD",
      "raw_notes": null
    }
  },
  "errors": []
}
```

Interactive docs: **`http://localhost:8000/docs`**

---

## Setup

Python 3.9+ (3.11+ recommended):

```bash
git clone <this-repo>
cd RedioAI

python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env — set your API key (see Configuration below)
```

## Configuration

| Variable | Description |
|----------|-------------|
| `REDIO_LLM_API_KEY` | **Preferred** — avoids shell `OPENAI_API_KEY` overriding your `.env` key |
| `OPENAI_API_KEY` | Fallback if not using `REDIO_LLM_API_KEY` |
| `OPENAI_BASE_URL` | OpenAI-compatible base URL (e.g. `https://openrouter.ai/api/v1`) |
| `OPENAI_MODEL` | Model ID — any OpenAI-compatible model with vision support |
| `PDF_RENDER_DPI` | Rasterization DPI for scanned PDFs (default `120`) |
| `MAX_IMAGE_SIDE` | Max image dimension in pixels (default `1280`) |
| `LLM_MAX_COMPLETION_TOKENS` | Token limit for LLM responses (default `4096`) |

**Recommended free setup (OpenRouter):**
```env
REDIO_LLM_API_KEY=sk-or-v1-...
OPENAI_BASE_URL=https://openrouter.ai/api/v1
OPENAI_MODEL=openrouter/free
```

**Direct OpenAI:**
```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
```

## Run locally

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- **Health:** `http://localhost:8000/health`
- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

## Docker

```bash
docker build -t claim-pipeline .
docker run -p 8000:8000 \
  -e REDIO_LLM_API_KEY=sk-or-v1-... \
  -e OPENAI_BASE_URL=https://openrouter.ai/api/v1 \
  -e OPENAI_MODEL=openrouter/free \
  claim-pipeline
```

---

## Project structure

```
RedioAI/
├── app/
│   ├── main.py              # FastAPI app — POST /api/process
│   ├── graph.py             # LangGraph workflow definition
│   ├── state.py             # Shared ClaimState TypedDict
│   ├── config.py            # Settings (reads .env)
│   ├── pdf_ops.py           # PDF → page images + text extraction
│   ├── llm_utils.py         # text_json_prompt + vision_json_prompt + retry logic
│   └── nodes/
│       ├── segregator.py    # Page classification (text-first, vision fallback)
│       ├── id_agent.py      # Identity extraction
│       ├── discharge_agent.py # Discharge summary extraction
│       ├── itemized_agent.py  # Itemized bill extraction
│       └── aggregator.py    # Merges all results
├── scripts/
│   └── generate_test_claim.py  # Generates a 9-page test PDF
├── final_image_protected.pdf   # Sample PDF from assignment
├── requirements.txt
├── Dockerfile
└── .env.example
```

## Technical decisions

- **Text-first, vision-fallback** — The segregator and all extraction agents first try to extract PDF text (fast, works with any LLM, no vision quota needed). If a page has no extractable text (scanned/image PDF), it falls back to vision classification.
- **Retry logic** — All LLM calls retry up to 3× with exponential backoff on 429 rate-limit errors.
- **Parallel extraction** — LangGraph fans out to ID, Discharge, and Itemized agents simultaneously after segregation.
- **No full PDF forwarded** — Agents receive only their classified page content (text snippets or images), never the full PDF bytes.
