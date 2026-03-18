from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient
from openpyxl import load_workbook

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from main import app


LOCATION_TYPE_MAP = {
    "FNR": "Funeral Home",
    "CHU": "Church",
}


def run_migrations(backend_dir: Path) -> None:
    upgrade = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=backend_dir,
        check=False,
        capture_output=True,
        text=True,
    )

    if upgrade.returncode == 0:
        print(upgrade.stdout.strip())
        return

    combined = f"{upgrade.stdout}\n{upgrade.stderr}".lower()
    if "already exists" in combined and "create table" in combined:
        # Legacy local DB may already contain tables without an alembic version row.
        stamp = subprocess.run(
            [sys.executable, "-m", "alembic", "stamp", "head"],
            cwd=backend_dir,
            check=True,
            capture_output=True,
            text=True,
        )
        if stamp.stdout.strip():
            print(stamp.stdout.strip())
        if stamp.stderr.strip():
            print(stamp.stderr.strip())
        return

    raise RuntimeError(
        "Failed to run migrations before sample import:\n"
        f"STDOUT:\n{upgrade.stdout}\nSTDERR:\n{upgrade.stderr}"
    )


def extract_deceased_name(ship_name: str, notes: str) -> str:
    patterns = [
        r"name\s+of\s+deceased\s*[:\-]\s*([A-Za-z][A-Za-z .'-]+)",
        r"deceased\s*[:\-]\s*([A-Za-z][A-Za-z .'-]+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, notes, flags=re.IGNORECASE)
        if match:
            return " ".join(match.group(1).split())

    return ship_name.strip() or "Unknown Person"


def split_name(name: str) -> tuple[str, str]:
    parts = [part for part in name.strip().split() if part]
    if not parts:
        return "Unknown", "Person"
    if len(parts) == 1:
        return parts[0], "Unknown"
    return parts[0], " ".join(parts[1:])


def extract_phone(text: str) -> str:
    match = re.search(r"(\+?\d[\d\-\s()]{7,}\d)", text)
    if not match:
        return "000-000-0000"
    return " ".join(match.group(1).split())


def extract_postal(address: str, notes: str) -> str:
    merged = f"{address} {notes}"

    us_zip = re.search(r"\b\d{5}(?:-\d{4})?\b", merged)
    if us_zip:
        return us_zip.group(0)

    canada_postal = re.search(r"\b[A-Z]\d[A-Z]\s?\d[A-Z]\d\b", merged, flags=re.IGNORECASE)
    if canada_postal:
        return canada_postal.group(0).upper().replace(" ", "")

    return "00000"


def clean_city(city: str) -> str:
    return city.replace(",", "").strip()


def normalize_row(row: list[object]) -> dict:
    ord_id = row[0]
    ship_loc_id = str(row[1] or "").strip().upper()
    ship_name = str(row[2] or "").strip()
    ship_address = str(row[3] or "").strip()
    ship_state = str(row[4] or "").strip().upper()
    ship_city = clean_city(str(row[5] or ""))
    occasion = str(row[7] or "").strip()
    notes = str(row[8] or "").strip() if len(row) > 8 and row[8] is not None else ""

    location_type = LOCATION_TYPE_MAP.get(ship_loc_id, "Business")
    deceased_name = extract_deceased_name(ship_name=ship_name, notes=notes)
    first_name, last_name = split_name(deceased_name)

    return {
        "source_order_id": ord_id,
        "occasion": occasion,
        "payload": {
            "first_name": first_name,
            "last_name": last_name,
            "city": ship_city or "Unknown",
            "state": ship_state or "NA",
            "zip": extract_postal(ship_address, notes),
            "phone": extract_phone(notes),
            "location_type": location_type,
            "funeral_home_name": ship_name or None,
            "delivery_address": ship_address or None,
        },
    }


def read_sample_orders(workbook_path: Path) -> list[dict]:
    workbook = load_workbook(workbook_path)
    sheet = workbook[workbook.sheetnames[0]]

    records: list[dict] = []
    for row in sheet.iter_rows(min_row=2, values_only=True):
        values = list(row)
        if not any(value is not None and str(value).strip() for value in values):
            continue
        records.append(normalize_row(values))

    return records


def submit_orders(records: list[dict]) -> tuple[list[dict], int]:
    submitted: list[dict] = []
    failed = 0

    with TestClient(app) as client:
        for record in records:
            response = client.post("/api/orders", json=record["payload"])
            if response.status_code != 201:
                failed += 1
                submitted.append(
                    {
                        "source_order_id": record["source_order_id"],
                        "http_status": response.status_code,
                        "error": response.text,
                    }
                )
                continue

            body = response.json()
            submitted.append(
                {
                    "source_order_id": record["source_order_id"],
                    "order_id": body["id"],
                    "status": body["status"],
                    "location_type": body["location_type"],
                }
            )

        trigger = client.post("/api/queue/trigger")
        trigger_summary = trigger.json() if trigger.status_code == 200 else {"error": trigger.text}

    print("QUEUE_TRIGGER_SUMMARY", trigger_summary)
    return submitted, failed


def main() -> None:
    backend_dir = Path(__file__).resolve().parents[1]
    repo_root = backend_dir.parent
    workbook_path = repo_root / "Sample_orders.xlsx"

    if not workbook_path.exists():
        raise FileNotFoundError(f"Sample workbook not found: {workbook_path}")

    run_migrations(backend_dir)

    records = read_sample_orders(workbook_path)
    submitted, failed = submit_orders(records)

    print("TOTAL_ROWS", len(records))
    print("FAILED_ROWS", failed)
    print("SUBMISSION_PREVIEW_START")
    for item in submitted[:10]:
        print(item)
    print("SUBMISSION_PREVIEW_END")


if __name__ == "__main__":
    main()
