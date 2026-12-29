def normalize_text(value):
    if value is None:
        return None

    return " ".join(value.casefold().split())


def normalize_grade(value):
    if value is None:
        return None

    normalized = normalize_text(value)

    prefixes = ("cgpa:", "gpa:")

    for prefix in prefixes:
        if normalized.startswith(prefix):
            normalized = normalized[len(prefix):].strip()
            break

    return normalized

def normalize_education_degree(degree, field_of_study):
    normalized_degree = normalize_text(degree)
    normalized_field = normalize_text(field_of_study)

    if normalized_field:
        suffix = f" in {normalized_field}"

        if normalized_degree.endswith(suffix):
            normalized_degree = normalized_degree[:-len(suffix)]

    return normalized_degree