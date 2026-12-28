import re


def validate_email(email: str) -> bool:
    if not email:
        return True
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_url(url: str) -> bool:
    if not url:
        return True
    pattern = r'^https?://.+'
    return bool(re.match(pattern, url))


def validate_github_username(username: str) -> bool:
    if not username:
        return True
    pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9-]*[a-zA-Z0-9])?$'
    return bool(re.match(pattern, username)) and len(username) <= 39


def validate_profile_data(data: dict) -> list:
    errors = []
    if not validate_email(data.get("email", "")):
        errors.append("Invalid email format")
    if not validate_url(data.get("portfolio", "")):
        errors.append("Portfolio must be a valid URL")
    if not validate_github_username(data.get("github_username", "")):
        errors.append("Invalid GitHub username format")
    return errors
