import json
import io
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse
from openpyxl import Workbook
from openpyxl.styles import Font
from app.database import get_db

router = APIRouter()

FRESHDESK_BASE = "https://ditto.freshdesk.com/a/tickets"

@router.get("/download")
async def download_xlsx():
    """Return the uploaded data as an Excel file with clickable Freshdesk URLs."""
    db = await get_db()
    try:
        cursor = await db.execute("SELECT * FROM cases ORDER BY chat_id")
        rows = await cursor.fetchall()
    finally:
        await db.close()

    if not rows:
        raise HTTPException(status_code=404, detail="No data available. Please upload a file first.")

    wb = Workbook()
    ws = wb.active
    ws.title = "Freshdesk Tickets"

    # Header
    headers = [
        "chat_id",
        "ops_owner_name",
        "ops_team_name",
        "policy_id_or_app_id",
        "application_or_policy_no",
        "Freshdesk CX Tickets",
        "Freshdesk Insurer Tickets",
        "By number of tickets (alias)",
    ]
    ws.append(headers)

    # Style header row
    for cell in ws[1]:
        cell.font = Font(bold=True)

    def format_tickets(ticket_list):
        if not ticket_list:
            return ""
        if len(ticket_list) == 1:
            t = ticket_list[0]
            # Excel HYPERLINK formula to show the ticket number but link directly
            return f'=HYPERLINK("{FRESHDESK_BASE}/{t}", "#{t}")'
        else:
            # If multiple, just return full raw URLs separated by newlines
            return "\n".join(f"{FRESHDESK_BASE}/{t}" for t in ticket_list)

    for row in rows:
        cx = json.loads(row["cx_tickets"] or "[]")
        insurer = json.loads(row["insurer_tickets"] or "[]")

        # Create row
        row_data = [
            row["chat_id"],
            row["ops_owner_name"],
            row["ops_team_name"],
            row["policy_id_or_app_id"],
            row["application_or_policy_no"],
            format_tickets(cx),
            format_tickets(insurer),
            row["ticket_alias"],
        ]
        ws.append(row_data)

    # Adjust column widths for better readability
    for col in ws.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            try:
                # If it's a hyperlink formula, just use a sensible default length instead of counting the whole string
                if isinstance(cell.value, str) and str(cell.value).startswith("=HYPERLINK"):
                    if max_length < 15:
                        max_length = 15
                elif len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = (max_length + 2)
        # Cap width at 50
        ws.column_dimensions[column].width = min(adjusted_width, 50)

    # Save to memory stream
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=freshdesk_tickets.xlsx"},
    )
