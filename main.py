from datetime import datetime, timezone
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

load_dotenv()

from models import LeadIn
from processor import normalize, ai_process
from storage import init_db, insert_lead, get_all_leads, export_to_excel
from notifier import send_telegram


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Lead Processor MVP", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)


@app.post("/submit")
def submit(data: LeadIn):
    lead = normalize(data)

    try:
        summary, classification = ai_process(lead)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI processing failed: {e}")

    lead["ai_summary"] = summary
    lead["classification"] = classification
    lead["created_at"] = datetime.now(timezone.utc).isoformat()

    lead_id = insert_lead(lead)
    lead["id"] = lead_id

    try:
        send_telegram(lead)
    except Exception as e:
        print(f"[main] Telegram notification failed: {e}")

    try:
        export_to_excel()
    except Exception as e:
        print(f"[main] Excel export failed: {e}")

    return {
        "ok": True,
        "id": lead_id,
        "classification": classification,
        "summary": summary,
    }


@app.get("/leads")
def list_leads():
    return get_all_leads()


@app.get("/leads/export")
def export_leads():
    path = export_to_excel()
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename="leads.xlsx",
    )


# Роздача статичних файлів — має бути ОСТАННЬОЮ, після всіх API-маршрутів
app.mount("/", StaticFiles(directory=".", html=True), name="static")
