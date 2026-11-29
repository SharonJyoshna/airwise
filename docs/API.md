# API

## `POST /api/advice`
Builds a personalised air-quality plan for a household.

**Request (JSON)**
| Field | Type | Notes |
|---|---|---|
| `city` | string, 2-80 chars | required |
| `home` | `apartment` \| `house` | default `apartment` |
| `fuel` | `lpg` \| `induction` \| `electric` \| `firewood` | default `lpg` |
| `commute` | `bus` \| `metro` \| `car` \| `bike` \| `walk` \| `work-from-home` | default `bus` |
| `groups` | list of `alone`, `children`, `elderly`, `asthma`, `pregnant` | unknown values are dropped |

**Response 200**: `summary`, `daily_routine[]`, `indoor_hacks[]`, `sustainable_alternatives[]`,
`impact[{choice, effect}]`, `source` (`gemini` or `rules`), `place`, `aqi`, `pm25`, `band`.

**Errors (JSON `{error}`)**: `400` invalid input, `404` city not found, `413` body over 4 KB, `429` rate limit (20/min per client).

## `GET /healthz`
Returns `{"ok": true}` for uptime checks.
