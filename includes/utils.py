import re
import secrets
from typing import Optional
import requests
from contentApp import schemas
from decouple import config
from includes import schemas

def generate_linking_code():
    CONST = "PUB"
    code = secrets.token_urlsafe(5)
    while True:
        if "_" in code or "-" in code:
            code = secrets.token_urlsafe(5)
        else:
            break
        
    return f"{CONST}-{code}"
    
    
    
    
def get_user_tracker_dict(user):
    publisher = (
        user.publisher.all().first() 
        if user.publisher.exists() 
        else user.publisher_profile
    )
    if publisher is None:
        return None
    
    return schemas.PublisherUserTracker(
        id=str(publisher.id),
        name=publisher.name,
        auth_user_id=str(user.id)
    ).dict()
    
    
def verify_user_from_slate(slate_token):
    """sample response = 
    {
        "user_full_name": "Bemshima Peter (None)",
        "avatar": "https://slate-static.s3.amazonaws.com/media/default_images/male.jpeg",
        "bio": null,
        "hobbies": null,
        "email": "bem.techdot@gmail.com",
        "gender": null,
        "date_of_birth": null,
        "phone_number": null,
        "first_name": "Bemshima",
        "last_name": "Peter",
        "middle_name": null,
        "lga": "",
        "state": "",
        "country": "",
        "timezone": "Africa/Lagos",
        "postal_code": null,
        "city": null,
        "compliance": []
    }
    """
    # used to verify a user profile
    
    headers = {
        "Authorization": f"Bearer {slate_token}"
    }
    slate_validation_url = f"{config('SLATE_BASE_URL')}/util/v2/profile/"
    
    response = requests.get(slate_validation_url, headers=headers)
    if response.status_code != 200: 
        return None, False
    return response.json(), True



def extract_and_remove_parentheses(s: str) -> tuple[str, Optional[str]]:
    """
    Checks if a string ends with content in parentheses.
    If it does, returns the string without the parentheses and the content within them.
    Otherwise, returns the original string and None.

    Args:
        s: The input string.

    Returns:
        A tuple containing:
        - The string with the content in parentheses removed (if applicable).
        - The content found within the parentheses, or None if no matching parentheses.
    """
    match = re.search(r"\s*\(([^)]+)\)$", s)
    if match:
        # Extract the content inside the parentheses
        content_in_parentheses = match.group(1)
        # Get the string before the parentheses
        string_without_parentheses = s[: match.start()].strip()
        return string_without_parentheses, content_in_parentheses
    else:
        return s, None

def extract_first_number(s: str) -> Optional[int]:
    """
    Extracts the first integer number found in a string.

    Args:
        s: The input string.

    Returns:
        The first integer found, or None if no integer is present.
    """
    match = re.search(r'\d+', s)
    if match:
        return int(match.group(0))
    return None
