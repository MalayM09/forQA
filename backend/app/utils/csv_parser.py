import pandas as pd
import json
import io
from typing import List, Dict, Any


REQUIRED_COLUMNS = {
    "chat_id",
    "Freshdesk CX Tickets",
    "Freshdesk Insurer Tickets",
}


def parse_ticket_string(raw: str) -> List[int]:
    """Convert '784070, 784140' → [784070, 784140]. Returns [] for empty/NaN."""
    if not raw or (isinstance(raw, float)):  # NaN comes in as float from pandas
        return []
    tickets = []
    for part in str(raw).split(","):
        part = part.strip()
        if part.isdigit():
            tickets.append(int(part))
    return tickets


def parse_csv(file_bytes: bytes) -> List[Dict[str, Any]]:
    df = pd.read_csv(io.BytesIO(file_bytes), dtype=str)
    df.columns = df.columns.str.strip()

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {missing}")

    records = []
    for _, row in df.iterrows():
        records.append({
            "chat_id":                  str(row.get("chat_id", "")).strip(),
            "ops_owner_name":           str(row.get("ops_owner_name", "")).strip(),
            "ops_team_name":            str(row.get("ops_team_name", "")).strip(),
            "policy_id_or_app_id":      str(row.get("policy_id_or_app_id", "")).strip(),
            "application_or_policy_no": str(row.get("application_or_policy_no", "")).strip(),
            "cx_tickets":               json.dumps(parse_ticket_string(row.get("Freshdesk CX Tickets"))),
            "insurer_tickets":          json.dumps(parse_ticket_string(row.get("Freshdesk Insurer Tickets"))),
            "ticket_alias":             row.get("By number of tickets (alias)"),
        })
    return records
