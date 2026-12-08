"""Ages in Tessaree are stored as whole months. Years are only ever derived
here, for showing ages to people; never store the output of these functions."""


def months_to_display(months):
    """12 -> '1 year', 18 -> '1 year 6 months', 9 -> '9 months', 0 -> 'birth'."""
    if not isinstance(months, int) or isinstance(months, bool) or months < 0:
        raise ValueError(f"age must be a whole, non-negative number of months, got {months!r}")
    if months == 0:
        return "birth"
    years, rest = divmod(months, 12)
    parts = []
    if years:
        parts.append(f"{years} year" + ("s" if years != 1 else ""))
    if rest:
        parts.append(f"{rest} month" + ("s" if rest != 1 else ""))
    return " ".join(parts)


def range_to_display(age_min, age_max):
    """(16, 36) -> 'typically 1 year 4 months to 3 years'. Ages are typical bands, never deadlines."""
    if age_min > age_max:
        raise ValueError("age_min is greater than age_max")
    return f"typically {months_to_display(age_min)} to {months_to_display(age_max)}"
