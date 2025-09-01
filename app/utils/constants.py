from pydantic import BaseModel
import datetime



PREMIMUM_CATALOGUE = "PREMIUM"
SLATE_CATALOGUE = "SLATE"

BOOK_CATALOGUES = (
    (SLATE_CATALOGUE,SLATE_CATALOGUE),
    (PREMIMUM_CATALOGUE,PREMIMUM_CATALOGUE)
)

class SubscriptionBaseModel(BaseModel):
    plan_name: str
    expiry_date: datetime.datetime



education_levels = [
    "Kindergarten", 
    "KG",
    "Nursery 1",
    "Nursery 2",
    "Primary 1",
    "Primary 2",
    "Primary 3",
    "Primary 4",
    "Primary 5",
    "Primary 6",
    "Junior Secondary School",
    "JSS1",
    "JSS2",
    "JSS3",
    "Senior Secondary School",
    "SSS1",
    "SSS2",
    "SSS3",
    "Nursery",
    "Reception",
    "Year 1",
    "Year 2",
    "Key Stage 2: Year 3",
    "Key Stage 2: Year 4",
    "Key Stage 2: Year 5",
    "Key Stage 2: Year 6",
    "Year 7",
    "Year 8",
    "Year 9",
    "Year 10",
    "Year 11",
    "Year 12",
    "Year 13",
    "Kindergarten (K)",
    "1st Grade (Grade 1)",
    "2nd Grade (Grade 2)",
    "3rd Grade (Grade 3)",
    "4th Grade (Grade 4)",
    "5th Grade (Grade 5)",
    "6th Grade (Grade 6)",
    "7th Grade (Grade 7)",
    "8th Grade (Grade 8)",
    "9th Grade (Grade 9)",
    "10th Grade (Grade 10)",
    "11th Grade (Grade 11)",
    "12th Grade (Grade 12)"
]