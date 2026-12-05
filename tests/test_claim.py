from dataclasses import replace
from openpyxl import Workbook
import pytest
from sheetclaim import Claim, verify


@pytest.fixture
def accounts(tmp_path):
    path = tmp_path / "accounts.xlsx"
    book = Workbook()
    s = book.active
    s.title = "Report"
    for address, value in {"A1": "단위: 백만원", "B2": "3개월", "D2": "연간",
                           "B3": 2025, "D3": 2025, "A4": "매출", "B4": 77,
                           "D4": 282, "A5": "Earnings per share:", "A6": "Diluted",
                           "D6": 13.64, "A7": "마진", "D7": 0.25, "A8": "합계",
                           "D8": "=SUM(D4:D6)"}.items():
        s[address] = value
    s.merge_cells("B2:C2")
    s.merge_cells("D2:E2")
    s["D7"].number_format = "0%"
    book.save(path)
    return path


def test_period_with_evidence(accounts):
    c = Claim("Report", "B4", "매출", 77, "million", 2025, 12)
    result = verify(accounts, c)
    assert result.status == "mismatch" and result.evidence["B2"] == "3개월"
    assert verify(accounts, replace(c, months=3)).status == "match"
    assert verify(accounts, replace(c, value=282000000, unit="one", cell="D4")).status == "match"


@pytest.mark.parametrize("metric,cell,num,unit", [
    ("Earnings per share Diluted", "D6", 13.64, "per_share"),
    ("마진", "D7", 25, "percent"),
])
def test_units(accounts, metric, cell, num, unit):
    c = Claim("Report", cell, metric, num, unit, 2025, 12)
    assert verify(accounts, c).status == "match"
    assert verify(accounts, replace(c, unit="million")).status == "mismatch"


def test_missing_units_and_formula(accounts):
    c = Claim("Report", "D4", "매출", 282, "million", 2025, 12)
    assert verify(accounts, c, region="A2:D4").status == "insufficient"
    assert verify(accounts, replace(c, cell="D8")).status == "insufficient"
    assert verify(accounts, replace(c, metric="다른 항목")).status == "mismatch"
