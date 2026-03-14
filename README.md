# 🟢 Fed Liquidity Stress Monitor

A real-time macro indicator dashboard that tracks Federal Reserve liquidity conditions and signals potential QE/QT policy shifts.

![Fed Monitor](https://img.shields.io/badge/Fed-Monitor-green) ![Python](https://img.shields.io/badge/Python-3.8+-blue) ![FRED API](https://img.shields.io/badge/FRED-API-orange) ![Telegram](https://img.shields.io/badge/Telegram-Bot-blue)

## 📊 What It Tracks

| Indicator | Source | What It Means |
|-----------|--------|---------------|
| **Bank Reserves** | FRED (WRESBAL) | Fed balance sheet liquidity |
| **SOFR Spread** | FRED (SOFR - EFFR) | Funding market stress |
| **ON RRP Usage** | FRED (RRPONTSYD) | Excess liquidity parking |
| **Fed Language** | FOMC Statements | Policy stance signals |
| **Unemployment** | FRED (UNRATE) | Labor market health |

## 🚦 Scoring System

Each indicator scores 0-2 points:
- 🟢 **Green (0)** = Normal
- 🟡 **Yellow (1)** = Watch
- 🔴 **Red (2)** = Stress

**Total Score Interpretation:**
| Score | Status | Meaning |
|-------|--------|---------|
| 0-2 | 🟢 Normal Liquidity | QE nowhere near |
| 3-5 | 🟡 Stress Building | Worth watching |
| 6-10 | 🔴 Policy Easing Watch | Fed intervention likely |

## 📱 Sample Output

```
🟢 FED LIQUIDITY MONITOR
March 14, 2026

━━━━━━━━━━━━━━━━━━━━
🟢 Bank Reserves
    $3.04T → • Abundant

🟢 SOFR Spread
    +1bp → • Stable

🔴 ON RRP Usage
    $0B → • Depleted

🟢 Fed Language
    "ample" • Confident

🟢 Unemployment
    4.4% → • Holding

━━━━━━━━━━━━━━━━━━━━

Score: 2/10
Status: NORMAL LIQUIDITY
Verdict: QE nowhere near the table.

Next update: March 21, 2026
```

## 🚀 Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/fed-liquidity-monitor.git
cd fed-liquidity-monitor
```

### 2. Install dependencies
```bash
pip3 install requests telepot
```

### 3. Get your API keys
- **FRED API Key** (free): https://fred.stlouisfed.org/docs/api/api_key.html
- **Telegram Bot Token**: Message @BotFather on Telegram

### 4. Configure
Edit `fed_monitor.py` and add your FRED API key:
```python
FRED_API_KEY = "your-key-here"
```

### 5. Run
```bash
# Terminal output
python3 fed_monitor.py

# Telegram-optimized output
python3 fed_monitor_tg.py
```

## 🤖 Telegram Bot Integration

### With OpenClaw (Recommended)
1. Install [OpenClaw](https://openclaw.ai)
2. Configure Telegram channel
3. Ask the bot: "Run python3 ~/fed_monitor_tg.py and send to Telegram"

### Standalone Listener
```bash
python3 telegram_listener.py
```
Then send `/report` in your Telegram group.

## 📁 Project Structure

```
fed-liquidity-monitor/
├── fed_monitor.py          # Main script (terminal output)
├── fed_monitor_tg.py       # Telegram-optimized formatting
├── telegram_listener.py    # Listens for /report command
├── requirements.txt        # Python dependencies
└── README.md
```

## 🔧 Customization

### Adjust Thresholds
Edit the `THRESHOLDS` dict in `fed_monitor.py`:
```python
THRESHOLDS = {
    "bank_reserves": {"green_above": 3.0, "yellow_above": 2.5},
    "sofr_spread": {"green_below": 10, "yellow_below": 25},
    "on_rrp": {"green_above": 100, "yellow_above": 50},
    "unemployment": {"green_below": 4.5, "yellow_below": 5.5},
}
```

### Add More Indicators
The modular design makes it easy to add new FRED series. Just:
1. Add the series ID to `SERIES` dict
2. Create a `calc_*` function
3. Add thresholds
4. Include in the report generator

## 📈 Why These Indicators?

Based on macro research analyzing Fed policy shifts:

1. **Bank Reserves** - When reserves drop below $2.5T, funding stress emerges
2. **SOFR Spread** - Widening spread signals money market stress
3. **ON RRP** - Depleting RRP means excess liquidity is draining
4. **Fed Language** - Shift from "ample" to "adequate" signals concern
5. **Unemployment** - Rising unemployment triggers Fed easing

When multiple indicators turn red simultaneously, expect Fed policy response.

## 🙏 Credits

- Data: [Federal Reserve Economic Data (FRED)](https://fred.stlouisfed.org/)
- Bot Framework: [OpenClaw](https://openclaw.ai)
- Built by: [@Prajhan_026](https://twitter.com/Prajhan_026)

## 📄 License

MIT License - feel free to use, modify, and share!

---

**Star ⭐ this repo if you find it useful!**
