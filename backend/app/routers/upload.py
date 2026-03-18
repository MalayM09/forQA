from fastapi import APIRouter, UploadFile, File, HTTPException
from app.database import get_db
from app.utils.csv_parser import parse_csv
from app.models import UploadResponse

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=422, detail="Only .csv files are accepted.")

    contents = await file.read()
    if len(contents) > 20 * 1024 * 1024:  # 20 MB guard
        raise HTTPException(status_code=413, detail="File too large (max 20 MB).")

    try:
        records = parse_csv(contents)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    if not records:
        raise HTTPException(status_code=422, detail="CSV contains no data rows.")

    db = await get_db()
    try:
        await db.execute("DELETE FROM cases")   # full replace strategy
        await db.executemany(
            """INSERT INTO cases
               (chat_id, ops_owner_name, ops_team_name, policy_id_or_app_id,
                application_or_policy_no, cx_tickets, insurer_tickets, ticket_alias)
               VALUES (:chat_id, :ops_owner_name, :ops_team_name, :policy_id_or_app_id,
                       :application_or_policy_no, :cx_tickets, :insurer_tickets, :ticket_alias)""",
            records,
        )
        await db.commit()
    finally:
        await db.close()

    return UploadResponse(message="Uploaded successfully", rows_inserted=len(records))
