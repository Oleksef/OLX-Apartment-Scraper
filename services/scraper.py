import config
from models.apartment import Apartment
from parsers.page_list import fetch_pages
from parsers.apartment_page import fetch_apartment

import asyncio
from playwright.async_api import async_playwright, Browser

from utils.logger import get_logger


logger = get_logger(__name__)

SEMAPHORE = asyncio.Semaphore(config.CONCURRENCY)


async def start() -> list[Apartment]:
    """
    Initializes the scraper to fetch:
        1. Ad URLs going through pages of the "Apartment" category;
        2. Apartment ad data, saving it to the Apartment dataclass, and store them in list for the future loading to Google Sheets.
    :return:
    """
    logger.info('Step 1: Starting to collect ad URLs through pages...')
    urls = fetch_pages(max_pages=config.MAX_PAGES)

    if not urls:
        logger.error('No URLs collected. Check the OLX selectors or your network.')
        return []

    logger.info(f'Step 2: Starting to scrape {len(urls)} apartment pages using Playwright...')

    results = []

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            headless=config.HEADLESS,
            args=["--disable-blink-features=AutomationControlled"]
        )

        context = await browser.new_context(
            user_agent=('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'),
            locale='uk-UA',
            viewport={'width': 1440, 'height': 900},
            extra_http_headers={
                'Accept-Language': 'uk-UA,uk;q=0.9,en-US;q=0.8,en;q=0.7',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
                'sec-ch-ua': '"Chromium";v="124", "Google Chrome";v="124", "Not-A.Brand";v="99"',
                'sec-ch-ua-mobile': '?0',
                'sec-ch-ua-platform': '"Windows"',
            }
        )

        await context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )

        logger.info(f'Browser launched (headless={config.HEADLESS})')

        tasks = [parse_apartment(context, url) for url in urls]

        raw_results = await asyncio.gather(*tasks, return_exceptions=True)

        await context.close()
        await browser.close()
        logger.info('Browser closed.')

    for i, result in enumerate(raw_results):
        if isinstance(result, Exception):
            logger.error(f'Task {i}/{len(raw_results)} raised an exception: {result}')
        elif result is not None:
            results.append(result)

    logger.info(f'Scraping is completed: {len(results)}/{len(urls)} succeeded.')

    return results


async def parse_apartment(context, url) -> Apartment | None:
    """
    Scrape a single apartment page with semaphore limiting.
    :param context: Playwright browser context instance.
    :param url: A url to scrape apartment data from
    :return: Apartment instance or None
    """
    async with SEMAPHORE:
        page = await context.new_page()
        try:
            return await fetch_apartment(page, url)
        finally:
            await page.close()