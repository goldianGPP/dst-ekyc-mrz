import easyocr
import cv2
import base64
import numpy as np
import time
from ..utils import image_utils as ImgUtils
from datetime import datetime
from .mrz_parse_service import MrzParseService
from dst_ekyc_s3.service.s3_storage_service import S3StorageService
from dst_ekyc_maintenance.service.country_service import CountryService
from dst_ekyc_maintenance.service.gender_service import GenderService

import logging
logger = logging.getLogger("dst-ekyc-mrz")

reader = easyocr.Reader(["en"], detector='dbnet18')

class MrzService:

    bucket_id = "MRZ"

    def __init__(self, image):
        self.image = image
        self.storageService = S3StorageService()
        self.genderService = GenderService()
        self.countryService = CountryService()

    def perform_easyocr(self):
        image_data = base64.b64decode(self.image)
        image_array = np.frombuffer(image_data, np.uint8)
        image_cv = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
        try:
            current_timestamp = time.time()
            formatted_time = datetime.fromtimestamp(current_timestamp).strftime('%Y_%m_%d_%H_%M_%S')
            self.storageService.put_object(self.image, self.bucket_id, f"image_{formatted_time}.jpeg")
            result = reader.readtext(image_cv, batch_size=5)
            return result
        except Exception as e:
            logger.error(f"Failed at OCR: {e}")
            raise e

    def perform_ocr_mrz(self):
        data = self.perform_easyocr()
        mrz_parse_service = MrzParseService("TD3")
        return self.to_dto(mrz_parse_service.process(data))
    
    #assumingly private fungtion below
    def to_dto(self, mrz_result):
        dto = {}
        gender = self.genderService.by_code(mrz_result['sex'])
        country = self.countryService.by_alpha3(mrz_result['nationality'])

        dto['identityNo'] = mrz_result['doc_number']
        dto['fullName'] = mrz_result['names']
        dto['dateOfBirth'] = self.convert_date(mrz_result['birth_date'])
        dto['expiryDate'] = self.convert_date(mrz_result['expiry_date'])
        dto['genderCode'] = gender.code
        dto['genderValue'] = gender.name
        dto['nationalityCode'] = country.alpha3
        dto['nationalityValue'] = country.description

        return dto
    
    def convert_date(self, input_date):
        input_date = str(input_date)
        date_object = datetime.strptime(input_date, '%y%m%d')
        formatted_date = date_object.strftime('%d/%m/%Y')

        return formatted_date
