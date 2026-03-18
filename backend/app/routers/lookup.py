import json
from fastapi import APIRouter, HTTPException, Query
from app.database import get_db
from app.models import LookupResponse, CaseRecord

router = APIRouter()


@router.get("/lookup", response_model=LookupResponse)
async def lookup(chat_id: str = Query(..., min_length=1)):
    chat_id = chat_id.strip().upper()
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT * FROM cases WHERE UPPER(chat_id) = ?", (chat_id,)
        )
        rows = await cursor.fetchall()
    finally:
        await db.close()

    if not rows:
        raise HTTPException(status_code=404, detail=f"No records found for chat_id {chat_id}")

    records = []
    for row in rows:
        records.append(CaseRecord(
            ops_owner_name=row["ops_owner_name"],
            ops_team_name=row["ops_team_name"],
            policy_id_or_app_id=row["policy_id_or_app_id"],
            application_or_policy_no=row["application_or_policy_no"],
            cx_tickets=json.loads(row["cx_tickets"] or "[]"),
            insurer_tickets=json.loads(row["insurer_tickets"] or "[]"),
            ticket_alias=row["ticket_alias"],
        ))

    return LookupResponse(chat_id=chat_id, records=records)
