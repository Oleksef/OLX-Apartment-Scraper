import random
from random import randint

import requests
from bs4 import BeautifulSoup
import time
from config import OLX_BASE_URL, OLX_CATEGORY_URL, HEADLESS

from utils.logger import get_logger


logger = get_logger(__name__)


HEADERS = {
    'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'),
    'Accept-Language': 'uk-UA,uk;q=0.9',
}


def fetch_pages(max_pages=2) -> list[str | None]:
    """
    Fetches ad URL from the "Apartment" category on OLX.ua using only Requests+BS4. Pagination is implemented.
    :param max_pages: maximum number of pages to fetch ad urls from.
    :return: list of ad urls.
    """
    parsed_urls = []

    session = requests.Session()
    session.headers.update(HEADERS)

    for page in range(1, max_pages + 1):
        url = OLX_CATEGORY_URL + str(page)

        logger.info(f'Fetching page {page}/{max_pages}: {url}')

        try:
            resp = session.get(url)
            resp.raise_for_status()
        except requests.exceptions.RequestException as e:
            logger.error(f'Failed to fetch page {page}: {e}')
            continue

        soup = BeautifulSoup(resp.content, 'html.parser')
        ad_urls = soup.select('[data-testid="listing-grid"] [data-testid*="card-title"] > a')
        if not ad_urls:
            logger.warning(f'No ad urls found for page {page}/{max_pages}: {url}')

        for i, ad in enumerate(ad_urls, start=1):
            ad_url = ad['href'].split('?search_reason')[0]
            if ad_url and ad_url not in parsed_urls:
                ad_url = OLX_BASE_URL + ad_url
                parsed_urls.append(ad_url)
                logger.debug(f'Added new URL {i}/{len(ad_urls)}: {ad_url}')
            elif ad_url in parsed_urls:
                logger.debug(f'Skipping existing URL {i}/{len(ad_urls)}: {ad_url}')
                continue
            elif not ad_url:
                logger.warning(f'Something went wrong, cannot fetch URL {i}/{len(ad_urls)}.')

        logger.debug(f'Added {len(ad_urls)} new URLs.')
        time.sleep(random.uniform(0.5, 3))

    logger.info(f'Fetched {len(parsed_urls)} ad URLs.')
    return parsed_urls
