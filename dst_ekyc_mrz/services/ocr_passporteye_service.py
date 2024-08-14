import os
import base64
from passporteye import read_mrz
import logging
from main.exceptions import BusinessException
from django.conf import settings
from io import BytesIO
from PIL import Image

logger = logging.getLogger("dst-ekyc-mrz")


class OcrPassporteyeService:
    def __init__(self, mrz_type=None):
        self.mrz_type = mrz_type
    
    def rotate(self, base64_image, angle):
        try:
            image_data = base64.b64decode(base64_image)
            image = Image.open(BytesIO(image_data))

            rotated_image = image.rotate(angle, expand=True)

            buffered = BytesIO()
            rotated_image.save(buffered, format="JPEG")

            rotated_base64 = base64.b64encode(buffered.getvalue()).decode("utf-8")
            return rotated_base64

        except Exception as e:
            logger.error(f"Error rotating image: {str(e)}")
            raise BusinessException("Error rotating image", "IMG-00001")

    def process(self, base64_image, file_name, angle):
        try:
            base64_image = self.rotate(base64_image, angle=angle)
            image_bytes = base64.b64decode(base64_image)
            temp_image_path = f"{settings.FILE_PATH}{file_name}"

            with open(temp_image_path, "wb") as image_file:
                image_file.write(image_bytes)

            mrz_data = read_mrz(temp_image_path)

            if mrz_data is not None:
                mrz_dict = mrz_data.to_dict()
                logger.info(f"result : {mrz_dict}")
                if self.mrz_type and self.mrz_type != mrz_dict["mrz_type"]:
                    raise BusinessException("Unsupported MRZ Type", "MRZ-00002")

                result = {
                    "doc": mrz_dict["type"].replace('<', ''),
                    "country": mrz_dict["country"].replace('<', ''),
                    "nationality": mrz_dict["nationality"].replace('<', ''),
                    "doc_number": mrz_dict["number"].replace('<', ''),
                    "birth_date": mrz_dict["date_of_birth"].replace('<', ''),
                    "expiry_date": mrz_dict["expiration_date"].replace('<', ''),
                    "sex": mrz_dict["sex"].replace('<', ''),
                    "names": (f"{mrz_dict['names']} {mrz_dict['surname']}").replace('<', ''),
                    "optional_data1": mrz_dict["personal_number"],
                    "hash_doc_number": mrz_dict["check_number"],
                    "hash_birth_date": mrz_dict["check_date_of_birth"],
                    "hash_expiry_date": mrz_dict["check_expiration_date"],
                    "final_hash": mrz_dict["check_composite"],
                    "hash_optional_data1": mrz_dict["check_personal_number"],
                    "valid_doc_number" : mrz_dict["valid_number"],
                    "valid_birth_date" : mrz_dict["valid_date_of_birth"],
                    "valid_expiry_date" : mrz_dict["valid_expiration_date"]
                }
                return result

            else:
                logger.error(f"MRZ Data not found")
                raise BusinessException("MRZ Data not found", "MRZ-00003")
        except BusinessException as be:
            logger.error(f"Unsupported MRZ Type")
            raise be
        except Exception as e:
            logger.error(f"Error processing MRZ: {str(e)}")
            raise BusinessException("Error processing MRZ", "MRZ-00004")
        finally:
            try:
                os.remove(temp_image_path)
            except Exception as e:
                logger.warning(f"Error removing temporary file: {str(e)}")
