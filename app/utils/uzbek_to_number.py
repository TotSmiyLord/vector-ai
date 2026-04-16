def uzbek_to_number(text: str) -> int | None:

    text = text.lower().replace("so‘m", "").replace("som", "").strip()

    units = {
        "nol": 0,
        "bir": 1,
        "ikki": 2,
        "uch": 3,
        "tort": 4,
        "besh": 5,
        "olti": 6,
        "yetti": 7,
        "sakkiz": 8,
        "toqqiz": 9,
        "on": 10,
        "yigirma": 20,
        "ottiz": 30,
        "qirq": 40,
        "ellik": 50,
        "oltmish": 60,
        "yetmish": 70,
        "sakson": 80,
        "toqsan": 90,
    }

    multipliers = {
        "ming": 1_000,
        "million": 1_000_000,
    }

    words = text.split()

    if not words:
        return None

    total = 0
    current = 0

    for word in words:

        if word in units:
            current += units[word]

        elif word in multipliers:
            if current == 0:
                current = 1
            total += current * multipliers[word]
            current = 0

        elif word.isdigit():
            current += int(word)

    total += current

    return total if total > 0 else None