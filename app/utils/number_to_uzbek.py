def number_to_words(n: int) -> str:
    units = [
        "", "bir", "ikki", "uch", "tort",
        "besh", "olti", "yetti", "sakkiz", "toqqiz"
    ]

    tens = [
        "", "on", "yigirma", "ottiz", "qirq",
        "ellik", "oltmish", "yetmish", "sakson", "toqsan"
    ]

    if n == 0:
        return "nol"

    result = []

    # millions
    if n >= 1_000_000:
        result.append(number_to_words(n // 1_000_000) + " million")
        n %= 1_000_000

    # thousands
    if n >= 1000:
        result.append(number_to_words(n // 1000) + " ming")
        n %= 1000

    # hundreds
    if n >= 100:
        result.append(units[n // 100] + " yuz")
        n %= 100

    # tens
    if n >= 10:
        result.append(tens[n // 10])
        n %= 10

    # units
    if n > 0:
        result.append(units[n])

    return " ".join(result)


def sum_to_text(amount: int) -> str:
    return f"{number_to_words(amount)} so‘m"