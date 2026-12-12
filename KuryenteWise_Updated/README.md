# KuryenteWise

KuryenteWise helps Filipino households estimate electricity costs, forecast the next bill and compare ways to save.

Course — Applications Development and Emerging Technologies (BSIT-3B)

Members — Joanah Loraine S. Mante and Angelie G. Opon

## Set up Supabase

1. Open your Supabase project. Under **Authentication → Sign In / Providers**, enable **Email** and allow new users to sign up. Keep **Confirm email** enabled for deployment. For quick testing in a development project, you can turn it off to sign in immediately after signup.
2. Under **Authentication → URL Configuration**, set **Site URL** to `http://localhost:8501` for local testing. Set it to your deployed HTTPS app URL when you go live. With confirmation enabled, users open the email link, then log in with their password. For public signups, configure a sender for confirmation emails in Supabase. [Supabase password authentication](https://supabase.com/docs/guides/auth/passwords)
3. Run [supabase_auth_migration.sql](supabase_auth_migration.sql) in the **SQL Editor**. It supports a fresh project and one using the original profile-code schema. Upgrading? Back up the database first. The migration preserves the old tables in the restricted `kw_legacy` schema. New accounts start with empty households because the old codes contain no verified account ownership.
4. Then run [supabase_bill_history_year_migration.sql](supabase_bill_history_year_migration.sql) for both the auth migration schema and any existing yearless schema. This adds the year-aware key and updates the RPCs used by the current app.
5. The three active tables in **public** are `profiles`, `appliances`, and `bill_history`. Each uses a UUID `user_id` and row-level security. In **Table Editor**, check that RLS is enabled on all three.
5. Get your project URL and **publishable** key from the project’s **Connect** dialog or **Settings → API Keys**. A legacy **anon** key also works. Put them in the Streamlit secrets described below. [Supabase API keys](https://supabase.com/docs/guides/getting-started/api-keys)

## Run locally

From the folder containing `app.py`, create a fresh Python environment. These commands use Windows PowerShell and Python 3.12.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (!(Test-Path .streamlit/secrets.toml)) {
    Copy-Item .streamlit/secrets.toml.example .streamlit/secrets.toml
}
```

On macOS or Linux, use `python3 -m venv .venv`, activate it with `source .venv/bin/activate`, and copy the example file if needed. Edit `.streamlit/secrets.toml` to set `SUPABASE_URL` and `SUPABASE_KEY`. Accounts and autosave require these settings. Git ignores the local secrets file.

```powershell
streamlit run app.py
```

On Windows, you can also launch the configured project with `run.bat`. Open [KuryenteWise on localhost](http://localhost:8501). If PowerShell prevents activation, use `.\.venv\Scripts\python.exe -m streamlit run app.py` after installing the requirements with that same interpreter.

## User guide

Open **Sign up**, enter your full name and email, then enter the same password twice (at least eight characters). If email confirmation is enabled, confirm your address and use **Log in**. Once signed in, choose a page from the bottom menu.

| Page | What you can do |
| --- | --- |
| Home | Add appliances and set your electricity rate to estimate monthly usage and cost. **Load Demo Data** replaces the current household inputs with a sample. |
| History | Enter past bills in chronological order and see a next-month forecast. Bills are keyed by year and month, sorted chronologically, and can be edited or deleted. Forecasts show an indicative range, a rolling-origin MAE where available, and the appliance estimate beside the bill-history estimate. |
| Dashboard | Compare appliance costs and monthly trends. |
| Advisor | Rule-based savings tips and a simple question box. |
| What-If | Change daily usage with the sliders to compare projected costs. |
| Report | Download your household report as HTML or Markdown, or export the appliance table as CSV. |
| Data & Method | Review the 22-household dataset, formula, leave-one-out validation, limits and S1–S9 sources. |

The four-item bottom menu keeps primary destinations reachable; Savings Advisor and What-If remain available from the Save dashboard, and Data & Method is linked from the top bar. The language selector is in the top bar and applies to the calculator strings currently translated. Your saved rate, appliances and bills return when you sign in again. Reports are generated from the active household. Use **Log out** in the account area to end the session. A full browser reload can require a new login.

## Test locally with two accounts

1. Sign up as the first test user. On Home, add an appliance with a recognizable name. In History, enter a bill. Open Report and check both values.
2. On a narrow screen, tap each of the four primary menu items. Check that the active item is highlighted, the menu stays at the bottom as you scroll, and you can reach the last control, including the Advisor chat box.
3. Log out. The compact login popover should be available, including when you open a bookmarked Report URL. Guest users should still be able to estimate a bill without opening it. Sign up as a second user. Home and History should be empty and Report should prompt you to add appliances.
4. Sign back in as the first user. Check that the original appliance and bill return. Also try a wrong password and mismatched signup passwords to verify the form feedback.

## Deploy to Streamlit Community Cloud

Push the project files to your GitHub repository. In [Streamlit Community Cloud](https://share.streamlit.io), choose **Create app**, then select the repository, branch and path to `app.py`. In **Advanced settings**, choose Python 3.12 and enter the same TOML settings under **Secrets**. Deploy and update Supabase’s Site URL to the deployed app address. [Community Cloud deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

Built with Streamlit, pandas, NumPy, scikit-learn, Plotly and Supabase. No generative AI: tips are rule-based and the forecast is a rule-based weighted and seasonal-naive methods on the user’s own bills. Peer comparison uses our own 22-household dataset (data/households.csv).

## Method, validation and sources

No generative AI is used. Everything is rule-based or fitted on our own data.

- **Estimate:** monthly kWh = watts x qty x hours/day x 30 / 1000 x duty cycle. The first part is the DOE PELP Code of Practice formula (power input x daily operating hours x 30). The duty cycle applies to aircon only (0.47, fitted on our 4 aircon households because a compressor cycles on and off) and is 1 for everything else.
- **Forecast:** short histories use a weighted recent-bill estimate and broad range. With 12+ months, the app also compares a seasonal-naive candidate; it selects by rolling-origin MAE. In the workbook 14-month main-household series, seasonal naive had 12.0 kWh MAE on two actual holdout months versus 31.1 kWh for the weighted average on three; 11 training values are chart-derived estimates (about ±10 kWh). The margin is too small to claim a robust winner. This is not a guaranteed prediction; see Data & Method and `python validate_forecast.py`.
- **Households like yours:** hand-written kNN (k=3) on the 17 records excluding the five peso-derived entries. It is for comparison only and is **not** used for the bill estimate: in leave-one-out validation it is less accurate than the plain formula.
- **Validation:** run `python validate.py` (leave-one-out on `data/households.csv`). Current results (mean absolute error, kWh/month): all 22 households: formula 66.4, formula + aircon duty 64.1, kNN 80.9, average of the others 165.5; without the 5 peso-derived households (17): 37.9, 37.9, 44.1, 56.8. The correlation between estimate and actual bills is about 0.9. Percent error is still about 40% because many tenant households use very little electricity and the wattages are typical values.
- **Sources and data quality:** see [docs/SOURCES.md](docs/SOURCES.md). Saved copies are in `docs/sources/`; the Excel dataset is in `docs/data/`. Its 14-month bill series is reproduced with per-month quality flags in `data/main_household_monthly.csv`. S8 (Metro Manila) and S9 (Cebu, based on 1992 data) are historical context only. The PHP 15.39/kWh default is the mean from three bills belonging to one VECO household, not a current tariff.


## Year-aware history migration

Run `supabase_bill_history_year_migration.sql` after `supabase_auth_migration.sql` on either a fresh project or an upgraded project. If you use `supabase_schema.sql` directly, the extra migration is idempotent for the year column and RPCs. Existing month-only rows receive the current year because their original year cannot be recovered. New records use `(user_id, year, month)`. The migration updates the load/save RPCs. To roll back, use `supabase_bill_history_year_rollback.sql`; it retains year data and refuses rollback when it would make month-only entries ambiguous.

## Manual release checklist

- Guest: choose appliances, change hours and rate, load Common household, load Demo Data, and Start over; confirm the visible estimate follows each selection.
- Sign up/login: test valid and invalid credentials; confirm guest estimates work with no Supabase credentials configured.
- Rate restoration: edit the guest rate, then sign in to an account with a saved rate; verify account data loads first.
- Two accounts: add different appliance and bill values, switch accounts, and verify no household data crosses between them.
- History: add Dec and Jan across different years, add a duplicate month, edit and delete an entry, and confirm chronological order.
- Mobile: check 360 px, 768 px and 1280 px widths, the four primary navigation items, language control and Data & Method link.
- Supabase: apply the year migration on a test project and verify the updated RPCs and account persistence.

This checklist has not been executed against a live Supabase project in this workspace.
