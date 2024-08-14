import pytesseract
import cv2
import base64
import numpy as np
import time
from ..utils import image_utils as ImgUtils
from datetime import datetime
from .ocr_mrz_service import OcrMrzService
from .ocr_passporteye_service import OcrPassporteyeService
from dst_ekyc_s3.service.s3_storage_service import S3StorageService
from dst_ekyc_maintenance.service.country_service import CountryService
from dst_ekyc_maintenance.service.gender_service import GenderService
from main.exceptions import BusinessException

import logging
logger = logging.getLogger("dst-ekyc-mrz")
pytesseract.pytesseract.tesseract_cmd = '/usr/local/tesseract-5.0/bin/tesseract'

class OcrService:

    bucket_id = "MRZ"

    def __init__(self, image):
        self.image = image
        self.storageService = S3StorageService()
        self.genderService = GenderService()
        self.countryService = CountryService()

    def perform_tesseract_ocr(self, language='eng'):
        image_data = base64.b64decode(self.image)
        image_array = np.frombuffer(image_data, np.uint8)
        image_cv = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
        try:
            current_timestamp = time.time()
            formatted_time = datetime.fromtimestamp(current_timestamp).strftime('%Y_%m_%d_%H_%M_%S')
            self.storageService.put_object(self.image, self.bucket_id, f"image_{formatted_time}.jpeg")
            return pytesseract.image_to_data(image_cv, output_type=pytesseract.Output.DICT, lang=language)
        except pytesseract.TesseractError as e:
            logger.error(f"failed at reformating mrz result : {e}")
            raise e
        
    def perform_tesseract_passporteye(self):
        try:
            current_timestamp = time.time()
            formatted_time = datetime.fromtimestamp(current_timestamp).strftime('%Y_%m_%d_%H_%M_%S')
            file_name = f"image_{formatted_time}.jpeg"
            self.storageService.put_object(self.image, self.bucket_id, file_name)
            return file_name
        except pytesseract.TesseractError as e:
            logger.error(f"failed at reformating mrz result : {e}")
            raise e

        
    def perform_ocr_mrz(self, language='eng'):
        data = self.perform_tesseract_passporteye()
        ocr_mrz_service = OcrPassporteyeService("TD3")
        try:
            return self.to_dto(ocr_mrz_service.process(self.image, data, -5))
        except Exception as e:
            return self.to_dto(ocr_mrz_service.process(self.image, data, 0))

        
    
    #assumingly private fungtion below
    def to_dto(self, mrz_result):
        dto = {}
        gender = None
        country = None
        validation_threshold = 4
        validation_count = 0
        try:
            gender = self.genderService.by_code(mrz_result['sex'])
        except Exception as e:
            validation_count = validation_count + 1
            gender = None
        try:
            country = self.countryService.by_alpha3(mrz_result['nationality'])
        except Exception as e:
            validation_count = validation_count + 1
            country = None

        if mrz_result["valid_doc_number"] is False:
            validation_count = validation_count + 1
            dto['identityNo'] = ""
        else:
            dto['identityNo'] = mrz_result['doc_number']
        dto['fullName'] = mrz_result['names']
        try:
            dto['dateOfBirth'] = self.convert_date(mrz_result['birth_date'])
        except Exception as e:
            validation_count = validation_count + 1
            dto['dateOfBirth'] = ""
        try:
            dto['expiryDate'] = self.convert_date(mrz_result['expiry_date'])
        except Exception as e:
            validation_count = validation_count + 1
            dto['expiryDate'] = ""
        if gender is not None:
            dto['genderCode'] = gender.code
            dto['genderValue'] = gender.name
        else:
            dto['genderCode'] = ""
            dto['genderValue'] = ""
        if country is not None:
            dto['nationalityValue'] = country.description
            dto['nationalityId'] = country.code
            dto['issuedCountryCode'] = country.alpha3
        else:
            dto['nationalityValue'] = ""
            dto['nationalityId'] = ""
            dto['issuedCountryCode'] = ""

        if validation_count >= validation_threshold:
            raise BusinessException("Unsupported MRZ Type", "MRZ-00002")

        return dto
    
    def convert_date(self, input_date):
        input_date = str(input_date)
        date_object = datetime.strptime(input_date, '%y%m%d')
        formatted_date = date_object.strftime('%d/%m/%Y')

        return formatted_date
