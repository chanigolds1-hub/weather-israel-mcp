import asyncio
import weather_Israel as w


async def main():
    print(await w.open_weather_forecast_israel())
    print(await w.enter_weather_forecast_city_israel("חיפה"))
    print(await w.select_weather_forecast_city_israel())
    print(w.page.url)
    print(await w.get_weather_forecast_content_israel())
    await asyncio.sleep(10)
    await w.browser.close()
    await w.playwright_app.stop()


asyncio.run(main())