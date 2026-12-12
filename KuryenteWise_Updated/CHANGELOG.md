# Changelog — KuryenteWise redesign

## December 12, 2026

### Fixed

- Home hour sliders now reset when loading presets, examples or clearing inputs; account rate loading clears the guest rate widget so the saved account rate is used.
- Bill entries now carry year and month, sort chronologically, reject duplicate months, and can be edited or deleted. A new Supabase migration adds a year column without removing saved readings; legacy month-only records are assigned the current year because the original year is unknowable.
- Forecasting no longer extrapolates a declining straight line as a confident point. Short histories show a broad indicative range; longer histories compare weighted recent average and seasonal-naive candidates by rolling-origin MAE where sufficient holdout months exist. On the supplied 14-month series seasonal naive won (12.0 kWh MAE over 2 actual holdouts) over weighted recent average (31.1 kWh over 3); 11 training readings are chart estimates, so this is only a tiny check. The appliance estimate is shown beside it.
- The 0.47 duty fit is limited to non-inverter aircon. Inverter duty is an explicitly assumed 1.0 because the project data do not identify inverter status.
- Peer percentile direction is corrected, and the five uncertain peso-derived records are excluded from nearest-household and percentile comparisons.
- The hero now describes the dataset as a convenience sample and identifies that only one household has VECO bills. S8 and S9 papers are saved and registered; S1 and S5 remain NOT YET saved.
- The UI uses `.streamlit/config.toml`, external `assets/theme.css`, a four-destination bottom menu, a top-bar language selector and Data & Method link, per-hour operating cost, household per-person estimate, and a label explainer.

### Chosen not to change

- No national comparison chart uses the NEECP 56/18/11 percentages because p. 14 does not establish that those figures are electricity-only.
- No “5-star inverter replacement” savings scenario was added because the source set does not give an efficiency gain that can support a numeric estimate.
- No low-income classifier or advice-mode switch was added: the project has no validated household income data. The advice content should not assume a fan can simply be switched off when ventilation is limited (S8, PDF pp. 14 and 20).
- Per-person estimates are available only for the user-provided household size. The project sample does not consistently contain household size, so peer per-person comparisons are omitted.
- No claims from S9 are presented as current values; its Cebu survey is based on 1992 data (p. 183).

### Manual verification still needed

- Run the year migration after `supabase_auth_migration.sql` on a backed-up fresh or existing Supabase test project, and verify the updated `kw_load_household` and `kw_save_household` RPCs. Existing records will receive the current year.
- Test guest-rate-to-saved-account-rate precedence, both accounts, history edits, and duplicate-year/month handling with real test accounts.
- Check 360 px, 768 px and 1280 px widths on the team's supported phones and desktops. The local UI was opened as a guest; signed-in navigation could not be tested without the team's Supabase project credentials and test account.
- Full translation coverage is not complete across all pages and auth forms. The global language control and core calculator copy use Bisaya, Tagalog and English; remaining page copy is still partly English.
- `python -m pytest tests -q` could not run because pytest is not installed in this environment. The six test functions were executed directly and passed. `python validate.py` completed successfully.

### Screen descriptions

- **Estimate, 360 px:** compact brand and language/account bar; the live bill summary appears before appliance selection; controls stack vertically, then selected appliance costs show PHP/hour and PHP/month. At 1280 px the hero and summary sit side by side, with a two-column appliance grid and wider result chart.
- **Track, 360 px:** year, month, kWh and PHP fields wrap into a stacked form; editable month rows precede the forecast range and chart. At 1280 px entry fields align across one row and the forecast chart uses the available page width.
- **Save dashboard, 360 px:** appliance bar and share chart stack vertically; links lead to Savings Advisor and What-If. At 1280 px the charts sit side by side with history underneath.
- **Savings Advisor and What-If:** remain available as deep-linked pages from Save; their existing cards/sliders retain their responsive Streamlit layout. At 360 px they stack; at 1280 px columns are used where provided by the pages.
- **Report and Data & Method:** retain downloadable report and source/validation content; narrow screens stack page controls and tables may scroll horizontally. Data & Method is reachable from the top bar rather than the bottom menu.

The workbook series was read from its `Monthly kWh` and `Data Status` sheets; 11 months are chart estimates and Sep–Nov 2026 are actual bills. The Estimate hero and empty Track screen were visually reviewed in a desktop browser. The other descriptions are based on the rendered page structures, not separate 360 px screenshots.
