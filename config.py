import locale
from dotenv import load_dotenv
from pathlib import Path
import os


env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)

# olx
OLX_BASE_URL = 'https://www.olx.ua'
OLX_CATEGORY_URL = 'https://www.olx.ua/uk/nedvizhimost/kvartiry/?currency=UAH&page='
MAX_PAGES = int(os.getenv('MAX_PAGES', 30))

# Playwright
HEADLESS = bool(os.getenv('HEADLESS', 'True'))
CONCURRENCY = int(os.getenv('CONCURRENCY', 5))

# Google
CREDENTIALS_PATH = os.getenv('GOOGLE_CREDENTIALS_PATH', 'service_account.json')
WORKSHEET_NAME = os.getenv('WORKSHEET_NAME', 'Apartment Sheet')
SHEET_KEY = os.getenv('SHEET_KEY', '1zA8P95Y4zVRXda2OPaDi73F6ajepkvyoeemOYDXdbts')
