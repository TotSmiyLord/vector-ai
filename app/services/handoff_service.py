def should_handoff(text: str):
    text = text.lower()

    triggers = [
        "operator",
        "odam",
        "jonli",
        "менеджер",
        "человек"
    ]

    return any(t in text for t in triggers)


def is_critical(text: str):
    text = text.lower()

    critical = [
        "yo‘qoldi",
        "o‘g‘irlandi",
        "firibgarlik",
        "pul yo‘qoldi"
    ]

    return any(c in text for c in critical)