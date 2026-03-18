from pydantic import BaseModel
from typing import List, Optional


class CaseRecord(BaseModel):
    ops_owner_name: Optional[str]
    ops_team_name: Optional[str]
    policy_id_or_app_id: Optional[str]
    application_or_policy_no: Optional[str]
    cx_tickets: List[int]
    insurer_tickets: List[int]
    ticket_alias: Optional[int]


class LookupResponse(BaseModel):
    chat_id: str
    records: List[CaseRecord]


class UploadResponse(BaseModel):
    message: str
    rows_inserted: int
