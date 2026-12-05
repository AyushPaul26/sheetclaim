"""Check citations made by FinSheet's cite_cells tool on Microsoft's FY25 Q4 workbook."""
import argparse
import json

from finsheet.mcp.server import tool_cite_cells
from sheetclaim import Claim, verify


def check(workbook, cell, amount):
    sheet = "Income Statements"
    claim = Claim(sheet=sheet, cell=cell, metric="Total revenue", value=amount,
                  unit="million", year=2025, months=12)
    citation = tool_cite_cells(f"FY2025 annual revenue was {amount:,} million.", sheet, [cell])
    return {"citation": citation, **verify(workbook, claim).as_dict()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook")
    workbook = parser.parse_args().workbook
    reports = [check(workbook, "B12", 76441), check(workbook, "F12", 281724)]
    print(json.dumps(reports, indent=2, ensure_ascii=False))
    if [r["status"] for r in reports] != ["mismatch", "match"]:
        raise SystemExit("Unexpected verdicts; confirm the workbook edition")
