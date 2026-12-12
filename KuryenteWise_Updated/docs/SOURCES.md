# Sources and data quality

Date checked: Dec 12, 2026. S1 and S5 remain **NOT YET saved**. The two user-provided studies are included under `docs/sources/`.

## Register

| ID | Source and specific use | Copy in project |
|---|---|---|
| S1 | DOE, PELP Implementing Guidelines presentation v2 (5.25.21), Code of Practice: monthly kWh = power input × daily operating hours × 30 | **NOT YET saved:** team should save the document or a verified archive copy |
| S2 | DOE PELP official portal: https://pelp.eumb.ph | Link only; product catalogue |
| S3 | DOE-EUMB, *National Energy Efficiency and Conservation Plan and Roadmap 2023–2050* (May 2023), p. 14: reported household consumption categories; values are not charted because the table does not establish an electricity-only denominator | `docs/sources/NEECP_and_Roadmap_2023-2050_Final_31_May_2023_FINAL.pdf` |
| S4 | CLASP, *From Informational to Comparative: The New Philippine Energy Label* (30 Nov 2022), pp. 3, 16: survey context and AC use | `docs/sources/PELP-Final-Report.pdf` |
| S5 | DOE PELP refrigerating appliances list, Jul–Dec 2024 | **NOT YET saved:** the legacy link no longer resolves |
| S6 | Main household VECO bills, Sep–Nov 2026: PHP 15.39/kWh mean of three bills | Kept by the team; not distributed in this project |
| S7 | KuryenteWise convenience sample and validation data (22 households) | `docs/data/KuryenteWise_real_household_data.xlsx`, `data/households.csv` |
| S8 | Sahakian & Steinberger (2011), “Energy Reduction Through a Deeper Understanding of Household Consumption: Staying Cool in Metro Manila,” *Journal of Industrial Ecology* 15(1), 31–48. PDF page 11, Table 1: NSO/DOE 2004 fan and AC usage benchmarks. PDF pp. 14 and 20: observed fan use and limits on individual choice in selected low-income homes. PDF pp. 15–19: cooling’s social and comfort services; three-household illustration in Table 2, p. 19. Metro Manila/national context, not a Cebu target. | `docs/sources/Sahakian_Steinberger_2011_Staying_Cool_Metro_Manila.pdf` |
| S9 | Bensel & Remedio (1995), “Residential energy use patterns in Cebu City, Philippines,” *Energy* 20(3), 173–187. Based on a 1992 survey. p. 183 discusses appliance ownership and the potential importance of refrigerators, lighting and AC; use as historical context only. | `docs/sources/Bensel_Remedio_1995_Residential_Energy_Cebu.pdf` |

## KuryenteWise data quality

| Data quality | Households | How kWh was obtained |
|---|---:|---|
| Bill-based (VECO) | 1 | Meter readings on bills |
| Derived from peso bill | 5 | Amount divided by an assumed PHP 18/kWh |
| Interview-reported | 6 | Tenant meter readings reported in interviews |
| Interview-reported (VECO rate) | 10 | Tenant meter readings reported in interviews; peso amount uses VECO rate |

The five peso-derived records are excluded from percentile and nearest-household comparisons because their assumed conversion materially skews those comparisons. Validation still reports both all records and the 17-record subset without them. The sample is a convenience sample, not representative of Cebu households. Household size is not consistently available, so per-person sample comparisons are not made.
