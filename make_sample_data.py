"""Write synthetic case files to case_data/ so the notebook runs without the real case.

Every financial figure here is made up. Use the files with FORCE_DRY_RUN = True to
exercise the pipeline; results on them say nothing about the real case.
The brief is built from the source quotes the notebook's knowledge graph expects.
"""
import ast
import json
from pathlib import Path

from docx import Document
from openpyxl import Workbook

HERE = Path(__file__).parent
OUT = HERE / "case_data"

ANNUAL = {"ABC": ["11/30/2024", "11/30/2023", "11/30/2022"], "XYZ": ["07/31/2024", "07/31/2023", "07/31/2022"]}
QUARTERLY = {"ABC": ["05/31/2025", "02/28/2025", "11/30/2024", "08/31/2024"],
             "XYZ": ["04/30/2025", "01/31/2025", "10/31/2024", "07/31/2024"]}
REVENUE = {"ABC": 20_000_000, "XYZ": 1_000_000}      # latest synthetic year, in thousands
GROWTH = {"ABC": 1.04, "XYZ": 0.85}
MARGIN = {"ABC": (0.50, 0.44), "XYZ": (0.45, 0.52)}  # gross margin, operating expense ratio

FILES = {
    ("ABC", "financials", "annual"): "Company_Annual_Financials_ABC (2).xlsx",
    ("ABC", "financials", "quarterly"): "Company_Quarterly_Financials_ABC (2).xlsx",
    ("XYZ", "financials", "annual"): "XYZ_Annual_Financials (2).xlsx",
    ("XYZ", "financials", "quarterly"): "XYZ_Quarterly_Financials (2).xlsx",
    ("ABC", "balance_sheet", "annual"): "Company_Balance_Sheet_Annual_ABC (2).xlsx",
    ("ABC", "balance_sheet", "quarterly"): "Company_Balance_Sheet_Quarterly_ABC (3).xlsx",
    ("XYZ", "balance_sheet", "annual"): "XYZ_Balance_Sheet_Detailed_Annual (2).xlsx",
    ("XYZ", "balance_sheet", "quarterly"): "XYZ_Balance_Sheet_Quarterly_Detailed (2).xlsx",
}


def graph_quotes():
    """Read the evidence quotes out of the notebook's GRAPH_FACTS list."""
    notebook = json.loads((HERE / "consulting_agents.ipynb").read_text(encoding="utf-8"))
    source = next("".join(c["source"]) for c in notebook["cells"] if "GRAPH_FACTS = [" in "".join(c["source"]))
    facts = next(node.value for node in ast.parse(source).body
                 if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "GRAPH_FACTS")
    quotes = list(dict.fromkeys(fact.elts[3].value for fact in facts.elts))
    # The notebook requires each quote in exactly one paragraph, so drop quotes contained in longer ones.
    return [q for q in quotes if not any(q != other and q in other for other in quotes)]


def income_rows(company, revenue):
    gross, opex = MARGIN[company]
    return {"Total Revenue": revenue, "Cost of Revenue": [r - r * gross for r in revenue],
            "Gross Profit": [r * gross for r in revenue], "Operating Expense": [r * opex for r in revenue],
            "Operating Income": [r * (gross - opex) for r in revenue], "Net Income": [r * (gross - opex) * 0.8 for r in revenue]}


def balance_rows(revenue):
    share = {"Current Assets": 0.40, "Current Liabilities": 0.30, "Working Capital": 0.10, "Inventory": 0.15,
             "Cash, Cash Equivalents & Short Term Investments": 0.12, "Total Assets": 0.80, "Total Debt": 0.20,
             "Capital Lease Obligations": 0.20, "Stockholders' Equity": 0.30}
    return {name: [r * s for r in revenue] for name, s in share.items()}


def write_workbook(name, periods, rows):
    book = Workbook()
    sheet = book.active
    sheet.title = "Sheet1"
    sheet.append(["Breakdown", *periods])
    sheet.append(["All numbers in thousands"])
    for label, values in rows.items():
        sheet.append([label, *(round(v) for v in values)])
    book.save(OUT / name)


def main():
    OUT.mkdir(exist_ok=True)
    existing = [p.name for p in OUT.iterdir() if p.suffix in (".xlsx", ".docx")]
    if existing:
        raise SystemExit(f"{OUT} already holds case files; move them first so they are not overwritten.")
    for (company, statement, frequency), name in FILES.items():
        top = REVENUE[company]
        if frequency == "annual":
            periods = ANNUAL[company]
            revenue = [top / GROWTH[company] ** i for i in range(len(periods))]
        else:
            periods = QUARTERLY[company]
            revenue = [top / 4 * GROWTH[company] ** (-i / 4) for i in range(len(periods))]
        if statement == "financials":
            if frequency == "annual":
                periods, revenue = ["TTM", *periods], [top, *revenue]
            rows = income_rows(company, revenue)
        else:
            rows = balance_rows([r * (4 if frequency == "quarterly" else 1) for r in revenue])
        write_workbook(name, periods, rows)

    brief = Document()
    brief.add_paragraph("SYNTHETIC SAMPLE BRIEF. Not the real case.")
    for quote in graph_quotes():
        brief.add_paragraph(quote)
    brief.save(OUT / "Consulting challenge (2).docx")
    print(f"Wrote {len(FILES) + 1} synthetic files to {OUT}")


if __name__ == "__main__":
    main()
