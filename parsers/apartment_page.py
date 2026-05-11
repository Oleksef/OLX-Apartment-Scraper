import dateparser
from playwright.async_api import Page, TimeoutError
import re
from datetime import datetime

from utils.utils import isfloat
from models.apartment import Apartment
from utils.logger import get_logger


logger = get_logger(__name__)


async def fetch_apartment(page: Page, url) -> Apartment | None:
    """
    Fetches apartment data from the given page.
    :param page: Playwright Page instance.
    :param url: URL of the apartment page.
    :return: Apartment instance or None if there is no data.
    """
    try:
        await page.goto(url, timeout=30000, wait_until='domcontentloaded')
    except TimeoutError:
        logger.warning(f'Timeout loading: {url}')
        return None
    except Exception as e:
        logger.error(f'Something went wrong for {url}: {e}')
        return None

    apartment = Apartment(url=url)

    try:
        price = await page.get_by_test_id('ad-price-container').get_by_role('heading').inner_text()
        if price:
            price = price.replace(' ', '').strip()
            if price:
                if '$' in price:
                    apartment.currency = 'USD'
                elif '€' in price:
                    apartment.currency = 'EUR'
                else:
                    apartment.currency = 'UAH'

                price = price.replace('грн.', '').strip(' $€')
                apartment.price = float(price) if isfloat(price) else None

        parameters = page.get_by_test_id('ad-parameters-container')
        if parameters:
            floor = await parameters.get_by_text(re.compile('Поверх:', re.IGNORECASE)).inner_text()
            if floor:
                floor = floor.split(':')[-1].strip()
                apartment.floor = int(floor) if floor.isdigit() else None

            total_floor = await parameters.get_by_text(re.compile('Поверховість:', re.IGNORECASE)).inner_text()
            if total_floor:
                total_floor = total_floor.split(':')[-1].strip()
                apartment.total_floors = int(total_floor) if total_floor.isdigit() else None

            area = await parameters.get_by_text(re.compile('Загальна площа:', re.IGNORECASE)).inner_text()
            if area:
                area = area.split(': ')[-1].split()[0].strip()
                apartment.area = float(area) if isfloat(area) else None

        city = page.get_by_test_id('aside').get_by_text(re.compile('Місцезнаходження', re.IGNORECASE))
        if city:
            city = await city.locator('..').locator('p[data-nx-name]', has_not_text='Місцезнаходження').first.inner_text()
            if city:
                apartment.city = city.split(',')[0].strip() or None

        ad_type = await page.get_by_test_id('breadcrumbs').get_by_text(re.compile(r'(продаж|оренда)', re.IGNORECASE)).first.inner_text()
        ad_type_match = re.search(r'(продаж|оренда)', ad_type, re.IGNORECASE)
        if ad_type_match:
            match ad_type_match.group(1).lower():
                case 'оренда':
                    apartment.ad_type = 'Оренда'
                case 'продаж':
                    apartment.ad_type = 'Продаж'

        ad_date = await page.get_by_test_id('ad-posted-at').inner_text()
        if ad_date:
            ad_date = ad_date.lower().split('опубліковано')[-1].strip()
            if ad_date:
                apartment.ad_date = datetime.now().date() if 'сьогодні' in ad_date else dateparser.parse(ad_date, languages=["uk"]).date()

    except Exception as e:
        logger.error(f"Parsing error for {url}: {e}")
        return None

    logger.debug(f'Parsed apartment: price={apartment.price}, area={apartment.area}, '
                 f'floor={apartment.floor}/{apartment.total_floors}, city={apartment.city}, '
                 f'ad_type={apartment.ad_type}, ad_date={apartment.ad_date}, url={url}')

    return apartment
