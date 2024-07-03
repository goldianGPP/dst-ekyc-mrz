MRZ_PATTERN = {
    "TD1": [
        r"(?P<doc>[A|C|I][A-Z0-9<])(?P<country>[A-Z]{3})(?P<doc_number>[A-Z0-9<]{9})(?P<hash_doc_number>[0-9])(?P<optional_data1>[A-Z0-9<]{15})",
        r"(?P<birth_date>[0-9]{6})(?P<hash_birth_date>[0-9])(?P<sex>[M|F|X|<])(?P<expiry_date>[0-9]{6})(?P<hash_expiry_date>[0-9])(?P<nationality>[A-Z]{3})(?P<optional_data2>[A-Z0-9<]{11})(?P<final_hash>[0-9])",
        r"(?P<names>[A-Z0-9<]{30})",
    ],
    "TD2": [
        r"(?P<doc>[A|C|I][A-Z0-9<])(?P<country>[A-Z]{3})(?P<names>[A-Z0-9<]{31})",
        r"(?P<doc_number>[A-Z0-9<]{9})(?P<hash_doc_number>[0-9])(?P<nationality>[A-Z]{3})(?P<birth_date>[0-9]{6})(?P<hash_birth_date>[0-9])(?P<sex>[M|F|X|<])(?P<expiry_date>[0-9]{6})(?P<hash_expiry_date>[0-9])(?P<optional_data1>[A-Z0-9<]{7})(?P<final_hash>[0-9])",
    ],
    "TD3": [
        r"(?P<doc>P[A-Z0-9<])(?P<country>[A-Z]{3})(?P<names>[A-Z0-9<]{39})",
        r"(?P<doc_number>[A-Z0-9<]{9})(?P<hash_doc_number>[0-9])(?P<nationality>[A-Z]{3})(?P<birth_date>[0-9]{6})(?P<hash_birth_date>[0-9])(?P<sex>[M|F|X|<])(?P<expiry_date>[0-9]{6})(?P<hash_expiry_date>[0-9])(?P<optional_data1>[A-Z0-9<]{14})(?P<hash_optional_data1>[0-9])(?P<final_hash>[0-9])",
    ],
    "MRVA": [
        r"(?P<doc>V[A-Z0-9<])(?P<country>[A-Z]{3})(?P<names>[A-Z0-9<]{39})",
        r"(?P<doc_number>[A-Z0-9<]{9})(?P<hash_doc_number>[0-9])(?P<nationality>[A-Z]{3})(?P<birth_date>[0-9]{6})(?P<hash_birth_date>[0-9])(?P<sex>[M|F|X|<])(?P<expiry_date>[0-9]{6})(?P<hash_expiry_date>[0-9])(?P<optional_data1>[A-Z0-9<]{16})",
    ],
    "MRVB": [
        r"(?P<doc>V[A-Z0-9<])(?P<country>[A-Z]{3})(?P<names>[A-Z0-9<]{31})",
        r"(?P<doc_number>[A-Z0-9<]{9})(?P<hash_doc_number>[0-9])(?P<nationality>[A-Z]{3})(?P<birth_date>[0-9]{6})(?P<hash_birth_date>[0-9])(?P<sex>[M|F|X|<])(?P<expiry_date>[0-9]{6})(?P<hash_expiry_date>[0-9])(?P<optional_data1>[A-Z0-9<]{8})",
    ],
}
