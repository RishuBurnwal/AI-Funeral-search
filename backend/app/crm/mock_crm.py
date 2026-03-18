import json
from datetime import UTC, datetime
from zipfile import BadZipFile

from openpyxl import Workbook, load_workbook

from app.config import get_settings
from app.crm.base import CRMAdapter
from app.db.models import OrderStatus


def utcnow_iso() -> str:
    return datetime.now(UTC).isoformat()


class MockExcelCRMAdapter(CRMAdapter):
    HEADERS = [
        "order_id",
        "status",
        "updated_at",
        "deceased_name",
        "source_link",
        "viewing_visitation",
        "funeral_memorial_service",
        "graveside_burial",
        "funeral_home_name",
        "address",
        "city",
        "state",
        "date_time",
        "notes",
        "raw_json",
    ]

    def __init__(self) -> None:
        settings = get_settings()
        self.file_path = settings.resolve_path(settings.crm_excel_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_workbook()

    def _ensure_workbook(self) -> None:
        if self.file_path.exists():
            return
        self._create_workbook()

    def _create_workbook(self) -> None:
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "tasks"
        sheet.append(self.HEADERS)
        workbook.save(self.file_path)

    def upsert_task(self, order_id: str, status: OrderStatus, funeral_data: dict | None) -> None:
        self._ensure_workbook()
        try:
            workbook = load_workbook(self.file_path)
            sheet = workbook["tasks"]
        except (FileNotFoundError, KeyError, BadZipFile):
            self._create_workbook()
            workbook = load_workbook(self.file_path)
            sheet = workbook["tasks"]

        row_index = self._find_row(sheet, order_id)
        row_values = self._build_row(order_id=order_id, status=status, funeral_data=funeral_data)

        if row_index is None:
            sheet.append(row_values)
        else:
            for index, value in enumerate(row_values, start=1):
                sheet.cell(row=row_index, column=index, value=value)

        workbook.save(self.file_path)

    def _find_row(self, sheet, order_id: str) -> int | None:
        for row in range(2, sheet.max_row + 1):
            value = sheet.cell(row=row, column=1).value
            if value == order_id:
                return row
        return None

    def _build_row(self, order_id: str, status: OrderStatus, funeral_data: dict | None) -> list[str]:
        data = funeral_data or {}
        deceased_name = data.get("name", "")
        values = [
            order_id,
            status.value,
            utcnow_iso(),
            deceased_name,
            data.get("source_link", ""),
            data.get("viewing_visitation", ""),
            data.get("funeral_memorial_service", ""),
            data.get("graveside_burial", ""),
            data.get("funeral_home_name", ""),
            data.get("address", ""),
            data.get("city", ""),
            data.get("state", ""),
            data.get("date_time", ""),
            data.get("notes", ""),
            json.dumps(data, ensure_ascii=True),
        ]
        return values
