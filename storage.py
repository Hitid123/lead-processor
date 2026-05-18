import sqlite3
from datetime import datetime
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

DB_PATH = "leads.db"
EXCEL_PATH = "leads.xlsx"

HEADERS = ["ID", "Ім'я", "Email", "Телефон", "Компанія", "Повідомлення", "AI-резюме", "Класифікація", "Дата"]
FIELD_MAP = ["id", "name", "email", "phone", "company", "message", "ai_summary", "classification", "created_at"]

BADGE_COLORS = {"hot": "FFCDD2", "warm": "FFF9C4", "cold": "E1F5FE"}
HEADER_FILL = "1A1A2E"


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                email TEXT,
                phone TEXT,
                company TEXT,
                message TEXT NOT NULL,
                ai_summary TEXT,
                classification TEXT,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()


def insert_lead(record: dict) -> int:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            """
            INSERT INTO leads (name, email, phone, company, message, ai_summary, classification, created_at)
            VALUES (:name, :email, :phone, :company, :message, :ai_summary, :classification, :created_at)
            """,
            record,
        )
        conn.commit()
        return cursor.lastrowid


def get_all_leads() -> list[dict]:
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM leads ORDER BY id DESC").fetchall()
        return [dict(row) for row in rows]


def export_to_excel() -> str:
    leads = get_all_leads()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Ліди"

    # Header row
    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill("solid", fgColor=HEADER_FILL)
    for col, title in enumerate(HEADERS, 1):
        cell = ws.cell(row=1, column=col, value=title)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Data rows
    for row_idx, lead in enumerate(reversed(leads), 2):
        cls = lead.get("classification", "")
        fill_color = BADGE_COLORS.get(cls, "FFFFFF")
        row_fill = PatternFill("solid", fgColor=fill_color)

        for col_idx, field in enumerate(FIELD_MAP, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=lead.get(field, ""))
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            # Highlight classification column
            if field == "classification":
                cell.fill = row_fill
                cell.font = Font(bold=True)

    # Column widths
    widths = [6, 18, 26, 16, 20, 40, 50, 14, 20]
    for col, width in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = width

    ws.row_dimensions[1].height = 28
    ws.freeze_panes = "A2"

    wb.save(EXCEL_PATH)
    return EXCEL_PATH
