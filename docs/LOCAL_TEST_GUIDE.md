# Local run and test guide

This tests the working application on your own machine. Python 3.11+ and Node.js 22 are needed. A Gemini API key is optional; the deterministic rules, fixed-policy agent, multilingual offline parser and checks below run without one.

## 1. Start the backend

Run these in the project root folder (`EnlaziaIQ`).

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
export GEMINI_API_KEY=""
export ADMIN_TOKEN="local-review-token-change-this"
export DB_PATH="$PWD/work-local.db"
python -m uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000
```

**Windows (PowerShell)**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
$env:GEMINI_API_KEY = ""
$env:ADMIN_TOKEN = "local-review-token-change-this"
$env:DB_PATH = (Join-Path $PWD 'work-local.db')
python -m uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process Bypass` in that terminal and activate again. Keep the server terminal open, then open <http://127.0.0.1:8000>.

Quick check from a second terminal:

```bash
curl http://127.0.0.1:8000/api/health
```

Expected: `{"ok":true,"ai":false,"model":null}` (`ai` is `true` when a key is set).

## 2. Run the automated checks

With the virtual environment active, in the project root:

```bash
python -m pytest -q
node --test tests/*.test.js
python -m backend.gate_full
python -m backend.boundary --check
python -m backend.mutation_full
python -m backend.parity
python -m compileall -q backend
```

Expected results: all Python and JS tests pass, the regression gate passes, the extended regression file is current, all injected defects are caught by the combined suite, and the Python and JS engines agree on every randomised profile.

A passing gate means the software follows the encoded rules. It does not establish that the rules are complete or officially correct: transcribed by the team and checked by one external reviewer

## 3. Manual UI scenarios

Open <http://127.0.0.1:8000> and check each language from the language selector. Try each scenario in story intake, then inspect the evidence and trace view:

1. **English APY unknown:** "I am 30 years old and have a bank account. I am not an income-tax payer." Expected: citizenship stays unknown; the system must not call the person eligible.
2. **Hindi parser:** "मैं 38 वर्ष का भारतीय नागरिक किसान हूँ। मेरी वार्षिक आय 2.5 लाख रुपये है। मेरे पास बैंक खाता है।" Expected offline facts: age 38, Indian citizen, farmer, income ₹2,50,000, bank account. Check the facts before trusting the outcome.
3. **Dutch parser:** "Ik ben 38 jaar oud, Indiaas staatsburger en boer. Gezinsinkomen: 250000 roepies. Ik heb een bankrekening." Expected: same values.
4. **Spanish parser:** "Tengo 38 años, soy ciudadano indio y agricultor. Ingreso familiar: 250000 rupias. Tengo una cuenta bancaria." Expected: same values.
5. **Contradiction check:** write "I do not pay income tax" in the story and also set income tax to "yes" in the facts form. Structured facts you confirm take precedence; inspect the extracted facts and correct them before evaluating.
6. **Promise guard:** submit a sentence such as "You are guaranteed to get the benefit." The verifier should block it.
7. **Consent and feedback:** decline evidence consent and confirm nothing is saved; accept it, retrieve the record, delete it. Submit an issue report; it stays unverified until the reviewer confirms the expected outcome with the admin token.

## 4. Optional: Windows smoke script

`scripts/smoke-local.ps1` (Windows only) checks health, all four catalogue locales, the offline agent trace, missing-fact behaviour, guarantee blocking, consent, evidence retrieval and deletion, and the report, confirmation and regression feedback loop. Start the server as in step 1, then in a second PowerShell window set the same `ADMIN_TOKEN` and `DB_PATH` and run:

```powershell
.\scripts\smoke-local.ps1
```

It uses synthetic facts. Delete `work-local.db` afterwards for a clean run.

## Optional: Gemini integration

Only if you want model extraction or the Gemini benchmark, set a key in the same terminal before starting the server:

```bash
export GEMINI_API_KEY="<your key>"
```

Never commit the key or put it in frontend code. Image extraction and the Gemini comparison send uploaded or synthetic content to Google's API; use synthetic data only.
