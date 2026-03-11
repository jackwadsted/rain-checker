# 🌧 Rain Checker

A lightweight Python tool that checks the hourly rain forecast for your location and sends a push notification to your phone if rain is likely.

Runs automatically on a schedule via GitHub Actions. No server required.

---

## How it works

1. **GitHub Actions** triggers the script on a schedule (e.g. every morning, or every few hours)
2. The script calls **Open-Meteo** for the hourly rain probability forecast at your location
3. If rain probability exceeds a configurable threshold within a configurable lookahead window, it sends a push notification via **ntfy.sh**
4. The notification arrives on your phone: `Rain likely at 14:00 — close the loft windows`

```
GitHub Actions (cron)
        │
        ▼
  check_weather.py
        │
        ▼
  Open-Meteo API  ──►  Rain probability by hour
        │
        ▼
  Threshold check  (e.g. >60% in next 3 hours?)
        │
      YES │
        ▼
    ntfy.sh  ──►  Push notification on your phone
```

---

## Stack

| Component | Tool | Why |
|---|---|---|
| Weather data | [Open-Meteo](https://open-meteo.com/) | Free, no API key, accurate hourly rain probability |
| Push notifications | [ntfy.sh](https://ntfy.sh/) | Free, no app to build, one HTTP POST |
| Scheduler | GitHub Actions | Free, serverless, visible on your repo |
| Language | Python 3.11 | Minimal dependencies, readable |

---

## Project structure

```
rain-checker/
├── .github/
│   └── workflows/
│       └── check_rain.yml      # GitHub Actions schedule
├── check_weather.py            # Main script
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Install the ntfy app

Download [ntfy](https://ntfy.sh/) on your phone (iOS or Android). It's free and open source.

Subscribe to a topic — this is just a string you invent, e.g. `rain-checker-dfhejatu`. The more unique the better (it's public by default). You can also self-host ntfy for full privacy.

### 2. Fork or clone this repo

```bash
git clone https://github.com/jackwadsted/rain-checker
cd rain-checker
```

### 3. Set your GitHub Actions secrets and variables

In your repo → **Settings → Secrets and variables → Actions**:

| Name | Type | Value |
|---|---|---|
| `NTFY_TOPIC` | Secret | Your ntfy topic string |
| `LATITUDE` | Secret | Your latitude (e.g. `51.5013297`) |
| `LONGITUDE` | Secret | Your longitude (e.g. `-0.1418889`) |
| `RAIN_THRESHOLD` | Variable | Rain probability % to alert on (e.g. `30`) |
| `LOOKAHEAD_HOURS` | Variable | How many hours ahead to check (e.g. `3`) |

> **Finding your coordinates:** Go to [Google Maps](https://maps.google.com), right-click your location, and copy the coordinates shown.

### 4. Run locally (optional)

Create a `.env` file in the project root (see `.env.example` if provided) and fill in your values:
```
NTFY_TOPIC=your-topic
LATITUDE=your-latitude
LONGITUDE=your-longitude
RAIN_THRESHOLD=60
LOOKAHEAD_HOURS=3
```

Then run:
```bash
pip install -r requirements.txt
python check_weather.py
```

---

## Configuration

All configuration is driven by environment variables, making it easy to adjust without changing code.

| Variable | Default | Description |
|---|---|---|
| `NTFY_TOPIC` | *(required)* | Your ntfy topic name |
| `LATITUDE` | *(required)* | Location latitude |
| `LONGITUDE` | *(required)* | Location longitude |
| `RAIN_THRESHOLD` | `30` | Rain probability % that triggers an alert |
| `LOOKAHEAD_HOURS` | `3` | How many hours ahead to check |
| `NTFY_SERVER` | `https://ntfy.sh` | Override to use a self-hosted ntfy instance |

---

## GitHub Actions schedule

The workflow is configured to run at **7am and 12pm UTC** daily. Adjust the cron expression in `.github/workflows/check_rain.yml` to suit your needs.

```yaml
schedule:
  - cron: '0 7 * * *'   # 7am UTC daily
  - cron: '0 12 * * *'  # 12pm UTC daily
```

---

## Roadmap

- [ ] Add wind speed threshold (loft windows also care about wind)
- [ ] Sensor integration — replace notification trigger with a physical sensor on the loft window, confirm open/closed state before alerting
- [ ] Telegram or email as alternative notification channels
- [ ] "All clear" notification when rain has passed
- [ ] Web dashboard showing forecast and notification history

---

## Why I built this

I built this as a portfolio project to demonstrate API integration, scheduled automation, and clean Python design (and because I kept forgetting to close the loft windows). The codebase is intentionally simple and readable, designed to be extended with hardware sensors as a next step.

---

## License

MIT
