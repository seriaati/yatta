from __future__ import annotations

import re


def format_str(text: str) -> str:
    """Format a string by removing HTML tags, sprite presets, and ruby tags, and replacing pronouns.

    Args:
        text: The input string to format.

    Returns:
        The formatted string.
    """
    clean = re.compile(r"<.*?>|\{SPRITE_PRESET#[^\}]+\}")
    return remove_ruby_tags(replace_pronouns(re.sub(clean, "", text).replace("\\n", "\n")))


# Matches game placeholders like "#1[i]%" or "#2[f1]%": param index, then [i] (whole number)
# or [fN] (N decimal places), then an optional "%" meaning the param is a ratio to show x100.
PLACEHOLDER_PATTERN = re.compile(r"#(\d+)\[(?:i|f(\d+))\](%?)")


def replace_placeholders(
    string: str, params: dict[str, list[float | int]] | list[float | int] | None
) -> str:
    """Replace placeholders in a string with values from parameters.

    Handle both list-based and dictionary-based parameters; for dictionaries, the first value
    of each list is used. Placeholders without a matching parameter are left as they are.

    Args:
        string: The string containing placeholders.
        params: A dictionary or list of parameters to substitute.

    Returns:
        The string with placeholders replaced by values.
    """
    if params is None:
        return string

    def replace(match: re.Match[str]) -> str:
        index, decimals, percent = match.groups()
        if isinstance(params, list):
            if int(index) > len(params):
                return match.group()
            value = params[int(index) - 1]
        else:
            if index not in params:
                return match.group()
            value = params[index][0]

        if percent:
            value *= 100
        text = str(round(value)) if decimals is None else f"{value:.{decimals}f}"
        return text + percent

    return PLACEHOLDER_PATTERN.sub(replace, string)


def replace_pronouns(text: str) -> str:
    """Replace gendered pronouns in the format {F#female}/{M#male} with a combined format.

    Example:
        "{F#She}/{M#He} is here." -> "She/He is here."

    Args:
        text: The input string containing pronouns.

    Returns:
        The string with pronouns replaced.
    """
    female_pronoun_pattern = r"\{F#(.*?)\}"
    male_pronoun_pattern = r"\{M#(.*?)\}"

    female_pronoun_match = re.search(female_pronoun_pattern, text)
    male_pronoun_match = re.search(male_pronoun_pattern, text)

    if female_pronoun_match and male_pronoun_match:
        female_pronoun = female_pronoun_match.group(1)
        male_pronoun = male_pronoun_match.group(1)
        replacement = f"{female_pronoun}/{male_pronoun}"

        text = re.sub(female_pronoun_pattern, replacement, text)
        text = re.sub(male_pronoun_pattern, "", text)
        text = text.replace("#", "")

    return text


def remove_ruby_tags(text: str) -> str:
    """Remove ruby tags ({RUBY_B...} and {RUBY_E#}) from a string.

    Args:
        text: The input string containing ruby tags.

    Returns:
        The string with ruby tags removed.
    """
    # Remove {RUBY_E#} tags
    text = re.sub(r"\{RUBY_E#\}", "", text)
    # Remove {RUBY_B...} tags
    return re.sub(r"\{RUBY_B[^}]*\}", "", text)
