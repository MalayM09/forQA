import json
import io
import os
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse, HTMLResponse
from openpyxl import Workbook
from openpyxl.styles import Font
from app.database import get_db

router = APIRouter()

FRESHDESK_BASE = "https://ditto.freshdesk.com/a/tickets"
APP_BASE_URL = os.getenv("APP_BASE_URL", "http://localhost:8000")


@router.get("/redirect")
async def redirect_tickets(chat_id: str = Query(..., min_length=1)):
    """Serve a tiny HTML page that opens all Freshdesk tickets for a chat_id in new tabs."""
    chat_id = chat_id.strip().upper()
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT cx_tickets, insurer_tickets FROM cases WHERE UPPER(chat_id) = ?",
            (chat_id,),
        )
        rows = await cursor.fetchall()
    finally:
        await db.close()

    # Collect all unique ticket IDs across all rows for this chat_id
    all_tickets = []
    for row in rows:
        cx = json.loads(row["cx_tickets"] or "[]")
        insurer = json.loads(row["insurer_tickets"] or "[]")
        all_tickets.extend(cx)
        all_tickets.extend(insurer)

    # Deduplicate while preserving order
    seen = set()
    unique_tickets = []
    for t in all_tickets:
        if t not in seen:
            seen.add(t)
            unique_tickets.append(t)

    # Build the URLs list for JavaScript
    urls_js = json.dumps([f"{FRESHDESK_BASE}/{t}" for t in unique_tickets])

    if not unique_tickets:
        # Graceful handling: no tickets
        body_content = f"""
        <div class="card">
            <div class="icon">&#9888;</div>
            <h1>No Tickets Found</h1>
            <p>There are no Freshdesk tickets associated with <strong>{chat_id}</strong>.</p>
            <p class="hint">This chat ID may not have any linked CX or Insurer tickets.</p>
        </div>
        """
        script = ""
    else:
        ticket_labels = ", ".join(f"#{t}" for t in unique_tickets)
        body_content = f"""
        <div class="card">
            <div class="icon">&#10003;</div>
            <h1>Opening {len(unique_tickets)} ticket(s)</h1>
            <p>Chat ID: <strong>{chat_id}</strong></p>
            <p class="tickets">{ticket_labels}</p>
            <p class="hint">If tabs were blocked by your browser, click the links below:</p>
            <div class="links">
                {"".join(f'<a href="{FRESHDESK_BASE}/{t}" target="_blank">#{t}</a>' for t in unique_tickets)}
            </div>
        </div>
        """
        script = f"""
        <script>
            const urls = {urls_js};
            urls.forEach(function(url) {{
                window.open(url, '_blank');
            }});
        </script>
        """

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Freshdesk Tickets — {chat_id}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #f0f4ff 0%, #e8edf5 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }}
        .card {{
            background: #fff;
            border-radius: 16px;
            padding: 48px;
            max-width: 520px;
            width: 100%;
            text-align: center;
            box-shadow: 0 4px 24px rgba(0,0,0,0.08);
        }}
        .icon {{
            font-size: 48px;
            margin-bottom: 16px;
        }}
        h1 {{
            font-size: 22px;
            font-weight: 700;
            color: #1a1a2e;
            margin-bottom: 8px;
        }}
        p {{
            color: #64748b;
            font-size: 14px;
            margin-bottom: 6px;
        }}
        .tickets {{
            font-family: 'SF Mono', 'Fira Code', monospace;
            color: #334155;
            font-size: 13px;
            margin: 12px 0;
            word-break: break-word;
        }}
        .hint {{
            font-size: 12px;
            color: #94a3b8;
            margin-top: 16px;
        }}
        .links {{
            margin-top: 12px;
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            justify-content: center;
        }}
        .links a {{
            display: inline-block;
            padding: 6px 14px;
            background: #1e293b;
            color: #fff;
            text-decoration: none;
            border-radius: 8px;
            font-size: 13px;
            font-weight: 500;
            transition: background 0.2s;
        }}
        .links a:hover {{ background: #334155; }}
    </style>
</head>
<body>
    {body_content}
    {script}
</body>
</html>"""

    return HTMLResponse(content=html)


@router.get("/download")
async def download_xlsx():
    """Return the uploaded data as an Excel file with chat_id as clickable redirect links."""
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

    # Blue, underlined font for hyperlinked chat_ids
    link_font = Font(color="0563C1", underline="single")

    for row in rows:
        cx = json.loads(row["cx_tickets"] or "[]")
        insurer = json.loads(row["insurer_tickets"] or "[]")
        all_tickets = cx + insurer
        chat_id = row["chat_id"]

        # Ticket columns are now plain comma-separated numbers
        cx_display = ", ".join(str(t) for t in cx) if cx else ""
        insurer_display = ", ".join(str(t) for t in insurer) if insurer else ""

        # chat_id: hyperlink if there are tickets, plain text otherwise
        if all_tickets:
            redirect_url = f"{APP_BASE_URL}/api/redirect?chat_id={chat_id}"
            chat_id_value = f'=HYPERLINK("{redirect_url}", "{chat_id}")'
        else:
            chat_id_value = chat_id

        row_data = [
            chat_id_value,
            row["ops_owner_name"],
            row["ops_team_name"],
            row["policy_id_or_app_id"],
            row["application_or_policy_no"],
            cx_display,
            insurer_display,
            row["ticket_alias"],
        ]
        ws.append(row_data)

        # Apply link styling to clickable chat_ids
        if all_tickets:
            ws.cell(row=ws.max_row, column=1).font = link_font

    # Adjust column widths
    for col in ws.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            try:
                val = str(cell.value or "")
                if val.startswith("=HYPERLINK"):
                    if max_length < 15:
                        max_length = 15
                elif len(val) > max_length:
                    max_length = len(val)
            except:
                pass
        ws.column_dimensions[column].width = min(max_length + 2, 50)

    # Save to memory stream
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=freshdesk_tickets.xlsx"},
    )
