from typing import Optional, Union
from app.utils.constants import PREMIMUM_CATALOGUE, SLATE_CATALOGUE, BOOK_CATALOGUES
import datetime
from app.models import Book, UserProfile
from app.utils.pydantic_models import BookAdditionRecord
from contentApp.models import Content, School
import random
import string

free_plan_catalogues = [SLATE_CATALOGUE]

paid_plan_catalogues = [PREMIMUM_CATALOGUE]



def is_part_of_free_catalogue(item: Union[Book, Content]) -> bool:
    return item.catalogue in free_plan_catalogues


def is_part_of_paid_plan_catalogues(item: Union[Book, Content]) -> bool:
    return item.catalogue in paid_plan_catalogues

def get_user_subscription_plan(_user:UserProfile)-> dict:
    if _user.subscription_detail.get('plan_name') != None:
        return _user.subscription_detail
    
    school_id = _user.school_id
    school_instance = School.objects.filter(slate_id=school_id)
    if school_instance.exists():
        return school_instance.first().subscription_detail
    else:
        return _user.subscription_detail

def is_allowed_access_to_item(item: Union[Book, Content], user_profile_instance: UserProfile) -> bool:
    """
    This is a utility function that checks if a user
    is allowed to access an item, based on the subscription plan and the plan's expiry date
    """

    # get the user's subscription plan name and expiry date
    user_subscription_plan = get_user_subscription_plan(user_profile_instance)
    user_plan_name = user_subscription_plan.get("plan_name", "free")
    subscription_expiry_date: Optional[datetime.datetime] = None
    if user_plan_name != "free":
        subscription_expiry_date = user_subscription_plan.get("expiry_date")

    # check if the user is allowed to access the book
    if user_plan_name == "free":
        # users with free plan can access books only in free plan catalogue
        return is_part_of_free_catalogue(item)
    else:
        # users with premium plan can access books in premium and free plan catalogues
        if is_part_of_paid_plan_catalogues(item) or is_part_of_free_catalogue(item):
            current_date = datetime.datetime.now()
            if subscription_expiry_date and subscription_expiry_date >= current_date:
                return True
        return False

def is_school_allowed_access_to_item(item: Union[Book, Content], school_instance: School) -> bool:
    school_subscription_plan = school_instance.subscription_detail
    school_plan_name = school_subscription_plan.get("plan_name", "free")
    subscription_expiry_date: Optional[datetime.datetime] = None
    if school_plan_name != "free":
        subscription_expiry_date = school_subscription_plan.get("expiry_date")

    # check if the user is allowed to access the book
    if school_plan_name == "free":
        # users with free plan can access books only in free plan catalogue
        return is_part_of_free_catalogue(item)
    
    # if the school has brought the content return true
    elif str(item.id) in school_instance.brought_contents:
        return True
    
    else:
        # users with premium plan can access books in premium and free plan catalogues
        if is_part_of_paid_plan_catalogues(item) or is_part_of_free_catalogue(item):
            current_date = datetime.datetime.now()
            if subscription_expiry_date and subscription_expiry_date >= current_date:
                return True
        return False


def add_bookshelf_addition_record(book, user_profile):
    record = BookAdditionRecord(user_profile= str(user_profile.id),book_id= str(book.id), book_name=book.name, book_cover_url=book.book_cover.url, categories=book.categories)
    record = record.dict()
    book.shelf_additions.append(record)
    book.save()


def get_date_strings(start_date_str, end_date_str):
    date_format = "%Y-%m-%d"
    start_date = datetime.datetime.strptime(start_date_str, date_format)
    end_date = datetime.datetime.strptime(end_date_str, date_format)

    date_strings = []
    current_date = start_date

    while current_date <= end_date:
        date_strings.append(current_date.strftime(date_format))
        current_date += datetime.timedelta(days=1)

    return date_strings


def generate_link_code()->str:

    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))