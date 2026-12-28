# 🌦️ Weather Israel MCP

צ'אט בטרמינל שעונה על שאלות על מזג האוויר בישראל ובארה"ב.
הפרויקט כולל MCP Server שפותח דפדפן באמצעות Playwright, מחפש את העיר באתר
[Weather2day](https://www.weather2day.co.il/forecast) וקורא ממנו את התחזית.

## איך זה עובד?

| קובץ | תפקיד |
|---|---|
| `host.py` | הצ'אט, מדבר עם המודל |
| `client.py` | מחבר בין הצ'אט לשרתים |
| `weather_Israel.py` | MCP Server לישראל, באמצעות דפדפן |
| `weather_USA.py` | MCP Server לארה"ב, באמצעות API |
| `test_israel.py` | בדיקת הכלים של ישראל בלי מודל |

## הכלים של ישראל

1. `open_weather_forecast_israel` - פותח את אתר התחזית
2. `enter_weather_forecast_city_israel` - מקליד את שם העיר
3. `select_weather_forecast_city_israel` - בוחר את העיר מהרשימה
4. `get_weather_forecast_content_israel` - מחלץ ומנקה את התחזית עבור המודל (RAG)

**בחירת העיר:** הכלי מעדיף שם זהה למה שהוקלד, ואם אין כזה בוחר בפריט הראשון.
למשל, בחיפוש "חיפה" הפריט הראשון הוא "חוף הסטודנטים, חיפה" ולא העיר עצמה.

## התקנה והרצה

צריך להתקין [uv](https://docs.astral.sh/uv/) וליצור מפתח API של Anthropic.

```bash
uv sync
uv run playwright install chromium
```

יש להעתיק את `.env.example` לקובץ בשם `.env` ולהכניס בו את המפתח:

```
ANTHROPIC_API_KEY=your_anthropic_api_key
```

הרצת הצ'אט:

```bash
uv run host.py
```

בדיקת הכלים בלי מפתח:

```bash
uv run test_israel.py
```

## שאלות לדוגמה

- מה התחזית היום בחיפה?
- האם יירד מחר גשם בירושלים?
- יש אזהרות מזג אוויר בתל אביב?
- מתי הכי חם מחרתיים באילת?
- What is the weather forecast in New York?

התחזית השעתית לישראל כוללת את היום, מחר ומחרתיים.