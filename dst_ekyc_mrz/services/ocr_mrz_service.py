import re
from ..config import MRZ_PATTERN
import logging
from main.exceptions import BusinessException;
logger = logging.getLogger("dst-ekyc-mrz")


class OcrMrzService:
    def __init__(self, mrz_type=None):
        self.mrz_type = mrz_type
        self.mrz_type_counts = {mrz_type: 0 for mrz_type in MRZ_PATTERN.keys()}
        self.mrz_results = {
            mrz_type: {
                "mrz": [],
                "mrz_type": None,
                "pattern": [],
                "group": {},
            }
            for mrz_type in MRZ_PATTERN.keys()
        }

    def get_matched_groups(self, match):
        return match.groupdict()

    def find_detected_mrz_type(self):
        detected_mrz_type = max(self.mrz_type_counts, key=self.mrz_type_counts.get)
        return detected_mrz_type

    def process(self, data):
        if data:
            current_bottom = None
            current_top = None
            concatenated_text = ""
            for i in range(len(data["text"])):
                text = data["text"][i].strip()
                if text :
                    logger.info(text)
                    top = data["top"][i]
                    logger.info(f"top : {top}")
                    height = data["height"][i]
                    logger.info(f"top : {(height + top)}")

                    if current_bottom is not None and current_top is not None:
                        if top + height > current_bottom and top + height < current_top:
                            concatenated_text += text
                            continue
                        elif top > current_top and top < current_bottom:
                            concatenated_text += text
                            continue
                        else:
                            if concatenated_text:
                                self.processText(concatenated_text)
                                concatenated_text = ""
                    current_top = top
                    current_bottom = top + height

                    concatenated_text = text

            if concatenated_text:
                self.processText(concatenated_text)

        return self.get_result()
    
    def processText(self, text):
        if self.mrz_type:
            if self.mrz_type_counts[self.mrz_type] < len(MRZ_PATTERN[self.mrz_type]):
                regex_pattern = MRZ_PATTERN[self.mrz_type][
                    self.mrz_type_counts[self.mrz_type]
                ]
                match = re.match(regex_pattern, text)
                if match:
                    self.mrz_type_counts[self.mrz_type] += 1
                    self.mrz_results[self.mrz_type]["group"].update(
                        self.get_matched_groups(match)
                    )
                    self.mrz_results[self.mrz_type]["pattern"].append(
                        regex_pattern
                    )
                    self.mrz_results[self.mrz_type]["mrz"].append(text)
        else :
            for mrz_type, regex_patterns in MRZ_PATTERN.items():
                if self.mrz_type_counts[mrz_type] < len(regex_patterns):
                    regex_pattern = regex_patterns[
                        self.mrz_type_counts[mrz_type]
                    ]
                    match = re.match(regex_pattern, text)
                    if match:
                        self.mrz_type_counts[mrz_type] += 1
                        self.mrz_results[mrz_type]["group"].update(
                            self.get_matched_groups(match)
                        )
                        self.mrz_results[mrz_type]["pattern"].append(
                            regex_pattern
                        )
                        self.mrz_results[mrz_type]["mrz"].append(text)

    def get_result(self):
        detected_mrz_type = None
        if self.mrz_type:
            detected_mrz_type = self.mrz_type
        else:
            detected_mrz_type = self.find_detected_mrz_type()

        result = {}
        if self.mrz_type_counts[detected_mrz_type] == len(MRZ_PATTERN[detected_mrz_type]):
            try:
                for key, value in self.mrz_results[detected_mrz_type]["group"].items():
                    if key == "names":
                        result["names"] = (
                            self.mrz_results[detected_mrz_type]["group"]["names"]
                                .replace("<", " ")
                                .strip()
                                .replace("  ", " ")
                                .strip()
                        )
                    else:
                        result[key] = value.replace("<", "")
                result['mrz_type'] = detected_mrz_type
            except Exception as e:
                logger.error(f"failed at reformating mrz result : {e}")
                raise e

            return result
        else:
            logger.error(f"Format Not Supported")
            raise BusinessException("Format Not Supported", "MRZ-00001")
