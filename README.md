# Huron ERP Reporting Lab

Built for **Huron's Associate Consultant – Analytics (Oracle) role**. All data is **simulated** Oracle-style GL/AP data.

| Module | Result (simulated) |
| --- | --- |
| Legacy-to-ERP data migration with SQL validation | 50,150 legacy AP rows: **49,550 migrated, all 600 injected errors rejected** (orphan vendors, negative amounts, missing GL accounts, duplicates) |
| AP ageing report | INR 54.1 Cr open payables; **INR 38.7 Cr over 90 days** |
| GL summary by account | Spend by expense account for a trial-balance style report |

Run: `pip install pandas numpy duckdb pytest && python run.py && pytest -q`
