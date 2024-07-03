from ..models import Country
from main.exceptions import ResourceNotFound

import logging
logger = logging.getLogger("dst-ekyc-mrz")

class CountryService:
    def all(self):
        return Country.objects.all()

    def by_code(self, code):
        try:
            return Country.objects.get(pk=code)
        except Exception as e:
            logger.info(f"country code not found {e}")
            raise ResourceNotFound("country code not found")

    def by_alpha3(self, alpha3):
        try:
            return Country.objects.get(alpha3=alpha3)
        except Exception as e:
            logger.info(f"country alpha3 not found {e}")
            raise ResourceNotFound("country alpha3 not found")
