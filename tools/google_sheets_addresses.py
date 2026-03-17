"""
Google Sheets address lookup tool.
Uses Google service account JSON credentials.
"""

from pathlib import Path
from typing import List

import gspread

from config import (
    GOOGLE_SERVICE_ACCOUNT_JSON_PATH,
    GOOGLE_SHEETS_SPREADSHEET_ID,
    GOOGLE_SHEETS_WORKSHEET_NAME,
    ADDRESS_HEADER_ROW,
    ADDRESS_CITY_COLUMN,
    ADDRESS_VALUE_COLUMN,
)
from utils.logging import logger


def _normalize(value: str) -> str:
    return " ".join((value or "").strip().lower().split())


async def get_addresses_by_city(city: str) -> List[str]:
    """
    Fetch addresses from Google Sheets and filter by city.
    """
    if not GOOGLE_SERVICE_ACCOUNT_JSON_PATH:
        raise ValueError("GOOGLE_SERVICE_ACCOUNT_JSON_PATH is not set in config/.env")
    if not GOOGLE_SHEETS_SPREADSHEET_ID:
        raise ValueError("GOOGLE_SHEETS_SPREADSHEET_ID is not set in config/.env")

    credentials_path = Path(GOOGLE_SERVICE_ACCOUNT_JSON_PATH)
    if not credentials_path.exists():
        raise ValueError(f"Service account JSON not found: {credentials_path}")

    normalized_city = _normalize(city)
    if not normalized_city:
        return []

    client = gspread.service_account(filename=str(credentials_path))
    spreadsheet = client.open_by_key(GOOGLE_SHEETS_SPREADSHEET_ID)
    worksheet = (
        spreadsheet.worksheet(GOOGLE_SHEETS_WORKSHEET_NAME)
        if GOOGLE_SHEETS_WORKSHEET_NAME
        else spreadsheet.sheet1
    )
    values = worksheet.get_all_values()
    if not values:
        return []

    header_row_index = max(1, ADDRESS_HEADER_ROW) - 1
    if header_row_index >= len(values):
        return []

    headers = values[header_row_index]
    data_rows = values[header_row_index + 1 :]

    # Resolve column indices from header row (works even if there are duplicate/empty headers).
    city_col_idx = None
    address_col_idx = None
    for idx, col_name in enumerate(headers):
        name = _normalize(col_name)
        if city_col_idx is None and name == _normalize(ADDRESS_CITY_COLUMN):
            city_col_idx = idx
        if address_col_idx is None and name == _normalize(ADDRESS_VALUE_COLUMN):
            address_col_idx = idx

    if city_col_idx is None or address_col_idx is None:
        logger.warning(
            "Address columns not found. "
            f"Expected '{ADDRESS_CITY_COLUMN}' and '{ADDRESS_VALUE_COLUMN}'."
        )
        return []

    result: List[str] = []
    for row in data_rows:
        if city_col_idx >= len(row):
            continue
        row_city = _normalize(row[city_col_idx])
        if row_city != normalized_city:
            continue

        address = row[address_col_idx].strip() if address_col_idx < len(row) else ""
        if address:
            result.append(address)

    # Preserve order, remove duplicates.
    unique = list(dict.fromkeys(result))
    logger.info(f"Google Sheets lookup for city '{city}': {len(unique)} addresses")
    return unique
