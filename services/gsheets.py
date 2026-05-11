import gspread

import config
from models.apartment import Apartment
from utils.logger import get_logger


logger = get_logger(__name__)


def push_to_sheet(apartments: list[Apartment], worksheet_name='OLX.ua Apartments') -> None:
    """
    Pushes apartments data to Google Sheet starting from row 2 (ignores data table header).
    :param apartments: List of Apartment objects.
    :param worksheet_name: Sheet name to push data to. Default is "OLX.ua Apartments".
    """
    if not apartments:
        logger.warning('No apartments to write.')
        return

    logger.info(f'Writing {len(apartments)} rows to Google Sheets...')

    try:
        gc = gspread.service_account(filename=config.CREDENTIALS_PATH)
        worksheet = gc.open_by_key(config.SHEET_KEY).worksheet(config.WORKSHEET_NAME)

        worksheet.batch_clear(['A2:Z'])

        rows = [apt.to_row() for apt in apartments]

        worksheet.batch_update([{
            'range': 'A2',
            'values': rows
        }])

        logger.info(f"Successfully written {len(apartments)} apartments to '{config.WORKSHEET_NAME}'.")

    except Exception as e:
        logger.error(f"Failed to write to Google Sheets: {e}")
        raise

