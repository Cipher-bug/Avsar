def normalize_text(value):
    if value is None:
        return None

    return " ".join(value.casefold().split())