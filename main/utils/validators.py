_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")

def normalize_pin(pin: str) -> str:
    pin = pin.strip().translate(_DIGITS)
    if len(pin) != 10 or any(ch not in "0123456789" for ch in pin):
        raise ValueError("PIN must contain exactly 10 digits.")
    return pin