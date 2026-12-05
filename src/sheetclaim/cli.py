"""JSON interface for sheetclaim."""
import argparse
import json
from zipfile import BadZipFile

from . import Claim, verify


def main():
    parser = argparse.ArgumentParser(description="Check a structured claim against an XLSX file")
    parser.add_argument("workbook")
    parser.add_argument("claim", help="JSON object with sheet, cell, metric, value, unit, year and months")
    parser.add_argument("--region", help="A1 range including the headers and target")
    args = parser.parse_args()
    try:
        result = verify(args.workbook, Claim(**json.loads(args.claim)), region=args.region)
    except (OSError, ValueError, TypeError, BadZipFile) as exc:
        parser.exit(2, str(exc) + "\n")
    print(json.dumps(result.as_dict(), ensure_ascii=False))
    return {"match": 0, "mismatch": 1, "insufficient": 3}[result.status]
