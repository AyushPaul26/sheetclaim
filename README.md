# sheetclaim

Verify a structured numeric claim against the original Excel cells before an agent publishes a report. The result contains a verdict, reasons and the source cells used for the value, metric, scale and reporting period. Runs locally.

```sh
pip install https://github.com/RionHwang0/sheetclaim/releases/download/v0.1.0/sheetclaim-0.1.0-py3-none-any.whl
```

For a reproducible example, download Microsoft's [FY25 Q4 financial statements](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/FinancialStatementFY25q4) as `msft.xlsx`.

```python
from sheetclaim import Claim, verify

claim = Claim(sheet="Income Statements", cell="B12", metric="Total revenue",
              value=76441, unit="million", year=2025, months=12)
print(verify("msft.xlsx", claim).as_dict())
# mismatch: B6 says Three Months Ended June 30.
```

Change the period to 3 to verify the quarterly figure. The annual figure is 281724 million in F12. In the same table F28 is diluted earnings per share. Its unit is `per_share` and its annual value is 13.64. Use `metric="Earnings per share Diluted"` to include the section label.

```sh
sheetclaim msft.xlsx '{"sheet":"Income Statements","cell":"F12","metric":"Total revenue","value":281724,"unit":"million","year":2025,"months":12}'
```

Supply the number and its scale as stated in the claim. Scale names are `one`, `thousand`, `ten_thousand`, `million`, `hundred_million` and `billion`. Percent values use percentage points (12 for a 12% cell). Rates per share use `per_share`. Currency identity and exchange rates are outside this first release. Period lengths are 3, 6, 9 or 12 months. Korean unit headings such as `단위: 백만원` and period headers such as `연간` are supported.

The verifier works with literal numeric cells, explicit headers and numeric years. It does not recalculate Excel formulas. For multiple tables on a sheet, pass the table bounds including the unit and period headers as `region="A4:H28"` or `--region A4:H28`. Evidence and explicit mismatches take precedence over missing attributes. Missing or ambiguous header evidence otherwise yields `insufficient`. CLI exit codes are 0 for a match, 1 for a mismatch, 3 for insufficient evidence and 2 for invalid input.
