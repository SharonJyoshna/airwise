# AirWise: Urban Air Quality Assistant

A GenAI assistant that turns live air quality into a family-specific plan: low-emission daily routines, indoor air hacks, sustainable alternatives, and a plain explanation of the direct impact of each choice. Users tick off actions and watch their exposure score fall.

## How it works
1. User enters a city, household members, cooking fuel, commute and home type.
2. Backend fetches live AQI/PM2.5 from Open-Meteo (cached 15 min).
3. **Gemini** (`google-genai`, JSON mode) writes a personalised plan. Models are tried in order (`gemini-3.8-flash`, `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`) with retry and backoff on overload; if all fail, a rule-based plan answers so the app never breaks.
4. The page colours itself by AQI band and turns each recommendation into a tickable action.

## Architecture
```
app/
  __init__.py            application factory (dependency injection)
  config.py              environment-based settings
  constants.py           allowed inputs, AQI bands
  schemas.py             input validation -> Profile
  exceptions.py          domain errors
  routes.py              HTTP endpoints only
  security.py            security headers
  services/
    air_quality.py       Open-Meteo client (cached, timeouts)
    advisor.py           Gemini client (model chain, retries, validated JSON)
    fallback.py          rule-based plan if Gemini is unavailable
    planner.py           orchestrates the above
  utils/                 aqi.py, cache.py, rate_limiter.py
static/
  index.html, style.css
  js/api.js              network layer
  js/actions.js          plan -> tickable actions
  js/score.js            exposure-score maths
  js/render.js           DOM rendering (textContent only)
  js/main.js             wiring
tests/js/                Node tests for score.js and actions.js
.github/workflows/ci.yml lint + tests on every push
tests/                   one test module per backend module + conftest fixtures
wsgi.py                  entry point (gunicorn wsgi:app)
```

## Quality practices
- **Security:** allow-list validation, length limits, no `innerHTML`, strict CSP, rate limiting, secrets via env, non-root container.
- **Efficiency:** 15-minute AQI cache, request timeouts, stateless workers, model fallback chain.
- **Testing:** 56 Python tests (98% coverage, enforced at 95%) and JavaScript tests for the score and action logic; external services are replaced with fakes, so no network is needed.
- **Code quality:** type hints throughout (`app/types.py`), ruff lint config, narrow exception handling (programming errors are never swallowed), GitHub Actions CI runs ruff, formatting, mypy and tests on every push. See `docs/API.md` for the API.
- **Proxy-aware rate limiting** (ProxyFix) so each real client gets its own limit behind Render; request size limit; HSTS, CSP, Permissions-Policy and no-store on API responses.
- **Accessibility:** semantic HTML, labelled controls, live regions, skip link, visible focus, AA contrast, buttons with `aria-pressed`.

## Run locally
```bash
python -m venv venv && venv\Scripts\activate      # macOS/Linux: source venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env                              # then put your GEMINI_API_KEY in .env
python wsgi.py                                    # http://localhost:8080
pytest --cov=app
ruff check . && ruff format --check . && mypy
npm test                                          # JavaScript tests (Node 20+)
```

## Deploy
**Render (free):** New Web Service from this repo (uses `render.yaml`), add `GEMINI_API_KEY`.
**Cloud Run:** `gcloud run deploy airwise --source . --region asia-south1 --allow-unauthenticated --set-env-vars GEMINI_API_KEY=your_key`
