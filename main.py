import asyncio

from services.scraper import start
from services.gsheets import push_to_sheet
from utils.logger import get_logger


logger = get_logger('main')


async def main():
    logger.info('OLX Apartment Scraper is started.')

    apartments = await start()

    if not apartments:
        logger.warning('No data collected. Exiting without writing to Sheets.')
        return

    push_to_sheet(apartments)

    logger.info('Job is done!')


if __name__ == "__main__":
    asyncio.run(main())
