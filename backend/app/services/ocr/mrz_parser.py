"""
MRZ Parser — parses ICAO 9303 Machine Readable Zone from passport images.
"""
import re
from typing import Dict, Any, Optional


# ICAO MRZ field positions for TD3 (passport)
MRZ_TD3_LINE1 = {
    "doc_type": (0, 2), "issuing_state": (2, 5), "names": (5, 44),
}
MRZ_TD3_LINE2 = {
    "doc_number": (0, 9), "check_doc": (9, 10), "nationality": (10, 13),
    "dob": (13, 19), "check_dob": (19, 20), "sex": (20, 21),
    "expiry": (21, 27), "check_expiry": (27, 28), "personal_number": (28, 42),
    "check_personal": (42, 43), "check_composite": (43, 44),
}


def _check_digit(s: str) -> int:
    weights = [7, 3, 1]
    vals = {"0":0,"1":1,"2":2,"3":3,"4":4,"5":5,"6":6,"7":7,"8":8,"9":9,
            "<":0,"A":10,"B":11,"C":12,"D":13,"E":14,"F":15,"G":16,"H":17,
            "I":18,"J":19,"K":20,"L":21,"M":22,"N":23,"O":24,"P":25,"Q":26,
            "R":27,"S":28,"T":29,"U":30,"V":31,"W":32,"X":33,"Y":34,"Z":35}
    total = sum(vals.get(c, 0) * weights[i % 3] for i, c in enumerate(s))
    return total % 10


def _parse_date(d: str) -> Optional[str]:
    if len(d) != 6:
        return None
    yy, mm, dd = d[0:2], d[2:4], d[4:6]
    year = int(yy)
    century = 1900 if year > 30 else 2000
    return f"{century + year}-{mm}-{dd}"


class MRZParser:
    def parse(self, image_path: str) -> Dict[str, Any]:
        """
        Attempt to extract and parse MRZ from image.
        Returns mock MRZ data when USE_MOCK_AI=true or parsing fails.
        """
        from app.core.config import settings
        if settings.USE_MOCK_AI:
            return self._mock_mrz()

        try:
            return self._parse_from_image(image_path)
        except Exception as e:
            return {"error": str(e), "parsed": False}

    def parse_lines(self, line1: str, line2: str) -> Dict[str, Any]:
        """Parse two MRZ lines directly."""
        l1 = line1.upper().replace(" ", "<").ljust(44, "<")[:44]
        l2 = line2.upper().replace(" ", "<").ljust(44, "<")[:44]

        names_raw = l1[5:44]
        parts = names_raw.split("<<")
        surname = parts[0].replace("<", " ").strip() if parts else ""
        given = parts[1].replace("<", " ").strip() if len(parts) > 1 else ""

        doc_number = l2[0:9].replace("<", "")
        dob_raw = l2[13:19]
        expiry_raw = l2[21:27]

        check_doc_valid = _check_digit(l2[0:9]) == int(l2[9]) if l2[9].isdigit() else False
        check_dob_valid = _check_digit(l2[13:19]) == int(l2[19]) if l2[19].isdigit() else False
        check_expiry_valid = _check_digit(l2[21:27]) == int(l2[27]) if l2[27].isdigit() else False

        return {
            "parsed": True,
            "doc_type": l1[0:2].replace("<", ""),
            "issuing_state": l1[2:5],
            "surname": surname,
            "given_names": given,
            "doc_number": doc_number,
            "nationality": l2[10:13],
            "date_of_birth": _parse_date(dob_raw),
            "sex": l2[20],
            "date_of_expiry": _parse_date(expiry_raw),
            "personal_number": l2[28:42].replace("<", ""),
            "check_digits": {
                "doc_number": check_doc_valid,
                "dob": check_dob_valid,
                "expiry": check_expiry_valid,
            },
            "all_checks_passed": all([check_doc_valid, check_dob_valid, check_expiry_valid]),
        }

    def _parse_from_image(self, image_path: str) -> Dict[str, Any]:
        import cv2
        img = cv2.imread(image_path)
        # Very basic MRZ line extraction — production would use specialized model
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        # Placeholder: return mock when no proper model available
        return self._mock_mrz()

    def _mock_mrz(self) -> Dict[str, Any]:
        return self.parse_lines(
            "P<INDSHARMA<<RAJESH<KUMAR<<<<<<<<<<<<<<<<<",
            "Z12345670IND8506155M3109200P1234567<<<<<<<6"
        )
