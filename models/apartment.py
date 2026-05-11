from dataclasses import dataclass, field
from datetime import datetime, date


@dataclass
class Apartment:
    url: str
    price: float = None
    currency: str = None
    floor: int = None
    total_floors: int = None
    city: str = None
    area: float = None
    ad_type: str = None
    ad_date: date = None
    created_at: datetime = field(default_factory=datetime.now)

    @staticmethod
    def headers() -> list:
        return ['URL', 'Price', 'Currency', 'Floor', 'Total Floors', 'City', 'Area', 'Advertisement Type', 'Advertisement Date', 'created_at',]

    def to_row(self) -> list:
        """
        Serialize object to list for Google Sheets
        :return: Serialized list
        """
        return [
            self.url,
            self.price or '',
            self.currency or '',
            self.floor or '',
            self.total_floors or '',
            self.city or '',
            self.area or '',
            self.ad_type or '',
            self.ad_date.isoformat() if self.ad_date else '',
            self.created_at.strftime("%d.%m.%Y %H:%M:%S") if self.created_at else '',
        ]