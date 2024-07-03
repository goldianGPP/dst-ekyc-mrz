from ..models import Gender
from main.exceptions import ResourceNotFound

import logging
logger = logging.getLogger("dst-ekyc-mrz")

class GenderService:
    def all(self):
        return Gender.objects.all()

    def by_code(self, code):
        try:
            return Gender.objects.get(pk=code)
        except Exception as e:
            logger.info(f"gender code not found {e}")
            raise ResourceNotFound("gender code not found")
