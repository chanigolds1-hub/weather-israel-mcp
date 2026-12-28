from mcp.server.fastmcp import FastMCP
from playwright.async_api import TimeoutError as PlaywrightTimeout
from playwright.async_api import async_playwright


mcp = FastMCP("weather-Israel")

FORECAST_URL = "https://www.weather2day.co.il/forecast"
CITY_ITEMS = "#city_search_forecastautocomplete-list > div"

playwright_app = None
browser = None
page = None


# ---------- כלי 1: פתיחת האתר ----------
@mcp.tool()
async def open_weather_forecast_israel() -> str:
    """Open the Israeli weather forecast website in a browser.

    Always call this first when the user asks about weather in Israel.
    """
    global playwright_app, browser, page

    if page is None or page.is_closed():
        playwright_app = await async_playwright().start()
        browser = await playwright_app.chromium.launch(headless=False)
        page = await browser.new_page()

    await page.goto(FORECAST_URL, wait_until="domcontentloaded", timeout=60000)
    return "The forecast page is open. Next, enter the city name."


# ---------- כלי 2: הקלדת העיר ----------
@mcp.tool()
async def enter_weather_forecast_city_israel(city: str) -> str:
    """Type a city name into the search field of the open forecast page.

    Call this after open_weather_forecast_israel.

    Args:
        city: City name in Hebrew (e.g. חיפה, ירושלים)
    """
    if page is None or page.is_closed():
        return "The page is not open. Call open_weather_forecast_israel first."

    search = page.locator("#city_search_forecast")
    items = page.locator(CITY_ITEMS)

    for attempt in range(3):
        try:
            await search.fill("", timeout=10000)
            await search.press_sequentially(city, delay=100)
            await items.first.wait_for(timeout=5000)
            return f"Typed {city}. Next, select the city from the list."
        except PlaywrightTimeout:
            continue

    return "The city list did not open. Try a different spelling in Hebrew."


# ---------- כלי 3: בחירת העיר מהרשימה ----------
@mcp.tool()
async def select_weather_forecast_city_israel() -> str:
    """Select the city from the open list and load its forecast page.

    Call this after enter_weather_forecast_city_israel.
    """
    if page is None or page.is_closed():
        return "The page is not open. Call open_weather_forecast_israel first."

    items = page.locator(CITY_ITEMS)
    try:
        await items.first.wait_for(timeout=10000)
    except PlaywrightTimeout:
        return "No matching city was found. Try a different spelling in Hebrew."

    await page.wait_for_timeout(1000)
    city = (await page.locator("#city_search_forecast").input_value()).strip()
    names = await items.locator("input").evaluate_all("els => els.map(e => e.value)")
    index = names.index(city) if city in names else 0

    old_url = page.url.split("#")[0]
    try:
        await items.nth(index).click()
        await page.wait_for_url(
            lambda url: url.split("#")[0] != old_url,
            wait_until="domcontentloaded",
            timeout=30000,
        )
    except PlaywrightTimeout:
        return "The city was found, but its forecast page did not load."

    return f"The forecast page for {names[index]} is open."


# ---------- כלי 4: קריאת תוכן הדף ----------
DAY_TITLE = "תחזית שעתית ליום"


async def read_lines() -> list[str]:
    """Return the visible text of the page as clean, non-empty lines."""
    text = await page.locator("body").inner_text()
    return [line.strip() for line in text.splitlines() if line.strip()]


def day_section(lines: list[str], title: str) -> list[str]:
    """Return a day's title and the lines below it, up to the next day."""
    section = [title]
    for line in lines[lines.index(title) + 1:]:
        if line.startswith(DAY_TITLE):
            break
        section.append(line)
    return section


@mcp.tool()
async def get_weather_forecast_content_israel() -> str:
    """Read the forecast text from the open city forecast page.

    Returns warnings, current weather, and the hourly forecast
    for today and the next two days.
    Call this after select_weather_forecast_city_israel,
    and answer the user's question using the returned text only.
    """
    if page is None or page.is_closed():
        return "The page is not open. Call open_weather_forecast_israel first."

    await page.wait_for_timeout(2000)
    lines = await read_lines()
    titles = [line for line in lines if line.startswith(DAY_TITLE)][:3]
    if not titles:
        return "Could not find the forecast on the page."

    # אזהרות ומצב נוכחי, בלי התפריט ובלי הגרף
    result = []
    started = False
    in_chart = False
    for line in lines[:lines.index(titles[0])]:
        if line.startswith("עמוד הבית"):
            started = True
            continue
        if line == "Chart":
            in_chart = True
        if started and not in_chart and "טלגרם" not in line:
            result.append(line)
        if line.startswith("End of interactive chart"):
            in_chart = False

    # היום כבר פתוח בדף
    result += day_section(lines, titles[0])

    # פותחים את מחר ומחרתיים
    for title in titles[1:]:
        try:
            await page.get_by_text(title).first.click(timeout=5000)
        except PlaywrightTimeout:
            continue
        await page.wait_for_timeout(1000)
        result += day_section(await read_lines(), title)

        columns = "Hourly columns: temperature, rain (mm), humidity (%), wind speed, wind gusts"
    return (columns + "\n" + "\n".join(result))[:8000]



def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()