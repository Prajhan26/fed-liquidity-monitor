#!/usr/bin/env python3
"""
Fed Liquidity Stress Monitor - Telegram Optimized
Clean formatting for Telegram messages

Author: Prajhaan (Unhashed)
"""

import requests
import json
from datetime import datetime, timedelta
from pathlib import Path

# ============================================================
# CONFIGURATION
# ============================================================

FRED_API_KEY = "027b2cae72670d0248e40ce6aedb2b92"
FRED_BASE_URL = "https://api.stlouisfed.org/fred/series/observations"

# FRED Series IDs
SERIES = {
    "bank_reserves": "WRESBAL",
    "sofr": "SOFR",
    "effr": "EFFR",
    "on_rrp": "RRPONTSYD",
    "unemployment": "UNRATE",
}

# Thresholds
THRESHOLDS = {
    "bank_reserves": {"green_above": 3.0, "yellow_above": 2.5},
    "sofr_spread": {"green_below": 10, "yellow_below": 25},
    "on_rrp": {"green_above": 100, "yellow_above": 50},
    "unemployment": {"green_below": 4.5, "yellow_below": 5.5},
}

HISTORY_FILE = Path.home() / ".fed_monitor_history.json"

# ============================================================
# DATA FETCHING
# ============================================================

def fetch_fred_series(series_id: str, limit: int = 5) -> list:
    params = {
        "series_id": series_id,
        "api_key": FRED_API_KEY,
        "file_type": "json",
        "sort_order": "desc",
        "limit": limit,
    }
    try:
        response = requests.get(FRED_BASE_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data.get("observations", [])
    except Exception as e:
        print(f"Error fetching {series_id}: {e}")
        return []


def get_latest_value(series_id: str) -> tuple:
    observations = fetch_fred_series(series_id, limit=2)
    if not observations:
        return None, None
    for obs in observations:
        if obs["value"] != ".":
            return float(obs["value"]), obs["date"]
    return None, None


# ============================================================
# INDICATOR CALCULATIONS
# ============================================================

def calc_bank_reserves() -> dict:
    value, date = get_latest_value(SERIES["bank_reserves"])
    if value is None:
        return {"value": None, "display": "N/A", "status": "⚪", "score": 0, "label": "No Data"}
    value_t = value / 1_000_000
    thresholds = THRESHOLDS["bank_reserves"]
    if value_t >= thresholds["green_above"]:
        status, score, label = "🟢", 0, "Abundant"
    elif value_t >= thresholds["yellow_above"]:
        status, score, label = "🟡", 1, "Adequate"
    else:
        status, score, label = "🔴", 2, "Scarce"
    return {"value": value_t, "display": f"${value_t:.2f}T", "status": status, "score": score, "label": label, "date": date}


def calc_sofr_spread() -> dict:
    sofr, sofr_date = get_latest_value(SERIES["sofr"])
    effr, _ = get_latest_value(SERIES["effr"])
    if sofr is None or effr is None:
        return {"value": None, "display": "N/A", "status": "⚪", "score": 0, "label": "No Data"}
    spread_bp = (sofr - effr) * 100
    thresholds = THRESHOLDS["sofr_spread"]
    if abs(spread_bp) <= thresholds["green_below"]:
        status, score, label = "🟢", 0, "Stable"
    elif abs(spread_bp) <= thresholds["yellow_below"]:
        status, score, label = "🟡", 1, "Elevated"
    else:
        status, score, label = "🔴", 2, "Stressed"
    return {"value": spread_bp, "display": f"{spread_bp:+.0f}bp", "status": status, "score": score, "label": label, "date": sofr_date}


def calc_on_rrp() -> dict:
    value, date = get_latest_value(SERIES["on_rrp"])
    if value is None:
        return {"value": None, "display": "N/A", "status": "⚪", "score": 0, "label": "No Data"}
    value_b = value
    thresholds = THRESHOLDS["on_rrp"]
    if value_b >= thresholds["green_above"]:
        status, score, label = "🟢", 0, "Healthy"
    elif value_b >= thresholds["yellow_above"]:
        status, score, label = "🟡", 1, "Declining"
    else:
        status, score, label = "🔴", 2, "Depleted"
    return {"value": value_b, "display": f"${value_b:.0f}B", "status": status, "score": score, "label": label, "date": date}


def calc_unemployment() -> dict:
    value, date = get_latest_value(SERIES["unemployment"])
    if value is None:
        return {"value": None, "display": "N/A", "status": "⚪", "score": 0, "label": "No Data"}
    thresholds = THRESHOLDS["unemployment"]
    if value <= thresholds["green_below"]:
        status, score, label = "🟢", 0, "Holding"
    elif value <= thresholds["yellow_below"]:
        status, score, label = "🟡", 1, "Rising"
    else:
        status, score, label = "🔴", 2, "Elevated"
    return {"value": value, "display": f"{value:.1f}%", "status": status, "score": score, "label": label, "date": date}


def get_fed_language() -> dict:
    return {"value": "ample", "display": '"ample"', "status": "🟢", "score": 0, "label": "Confident", "date": "manual"}


# ============================================================
# HISTORY
# ============================================================

def load_history() -> dict:
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}


def save_history(data: dict):
    history = load_history()
    today = datetime.now().strftime("%Y-%m-%d")
    history[today] = data
    if len(history) > 10:
        sorted_dates = sorted(history.keys(), reverse=True)[:10]
        history = {d: history[d] for d in sorted_dates}
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)


def get_previous_reading() -> dict:
    history = load_history()
    if not history:
        return {}
    today = datetime.now().strftime("%Y-%m-%d")
    sorted_dates = sorted(history.keys(), reverse=True)
    for date in sorted_dates:
        if date != today:
            return history[date]
    return {}


def format_change(current: float, previous: float) -> str:
    if previous is None or current is None:
        return ""
    if current > previous:
        return "↑"
    elif current < previous:
        return "↓"
    else:
        return "→"


# ============================================================
# TELEGRAM-OPTIMIZED REPORT
# ============================================================

def get_verdict(total_score: int) -> tuple:
    if total_score <= 2:
        return "🟢", "NORMAL LIQUIDITY", "QE nowhere near the table."
    elif total_score <= 5:
        return "🟡", "STRESS BUILDING", "Liquidity conditions worth watching."
    else:
        return "🔴", "POLICY EASING WATCH", "Fed intervention probability rising."


def generate_telegram_report() -> str:
    """Generate clean Telegram-formatted report"""
    
    indicators = {
        "Bank Reserves": calc_bank_reserves(),
        "SOFR Spread": calc_sofr_spread(),
        "ON RRP Usage": calc_on_rrp(),
        "Fed Language": get_fed_language(),
        "Unemployment": calc_unemployment(),
    }
    
    total_score = sum(ind["score"] for ind in indicators.values())
    max_score = len(indicators) * 2
    
    previous = get_previous_reading()
    verdict_emoji, verdict_title, verdict_text = get_verdict(total_score)
    
    today = datetime.now()
    next_week = today + timedelta(days=7)
    
    # Build clean Telegram message
    lines = []
    lines.append(f"{verdict_emoji} *FED LIQUIDITY MONITOR*")
    lines.append(f"_{today.strftime('%B %d, %Y')}_")
    lines.append("")
    lines.append("━━━━━━━━━━━━━━━━━━━━")
    
    for name, data in indicators.items():
        prev_key = name.lower().replace(" ", "_")
        prev_data = previous.get(prev_key, {})
        prev_value = prev_data.get("value")
        change = format_change(data["value"], prev_value)
        change_str = f" {change}" if change else ""
        
        lines.append(f"{data['status']} *{name}*")
        lines.append(f"    {data['display']}{change_str} • {data['label']}")
        lines.append("")
    
    lines.append("━━━━━━━━━━━━━━━━━━━━")
    lines.append("")
    lines.append(f"*Score:* {total_score}/{max_score}")
    lines.append(f"*Status:* {verdict_title}")
    lines.append(f"*Verdict:* {verdict_text}")
    lines.append("")
    lines.append(f"_Next update: {next_week.strftime('%B %d, %Y')}_")
    
    # Save history
    history_data = {
        name.lower().replace(" ", "_"): {"value": data["value"], "score": data["score"]}
        for name, data in indicators.items()
    }
    save_history(history_data)
    
    return "\n".join(lines)


def main():
    print("\nFetching data from FRED...\n")
    report = generate_telegram_report()
    print(report)
    
    # Save to file
    output_file = Path.home() / "fed_monitor_output.txt"
    with open(output_file, "w") as f:
        f.write(report)
    print(f"\n[Report saved to {output_file}]")


if __name__ == "__main__":
    main()
