import re


def normalize_phone(phone: str) -> str:
    digits = re.sub(r"[^0-9+]", "", phone.strip())

    if digits.startswith("+"):
        return digits

    if digits.startswith("04") and len(digits) == 10:
        return "+61" + digits[1:]

    if digits.startswith("614") and len(digits) == 11:
        return "+" + digits

    if digits.startswith("1") and len(digits) == 11:
        return "+86" + digits

    if digits.startswith("861") and len(digits) == 13:
        return "+" + digits

    return digits


_AU_PATTERN = re.compile(r"^\+614\d{8}$")
_CN_PATTERN = re.compile(r"^\+861[3-9]\d{9}$")


def is_valid_phone(phone: str) -> bool:
    return bool(_AU_PATTERN.match(phone) or _CN_PATTERN.match(phone))
