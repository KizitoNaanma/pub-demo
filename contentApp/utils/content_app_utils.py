from datetime import datetime
import openpyxl
import requests
from decouple import config



def value_to_fraction(cell_value):
    """Convert a datetime object or a string to its fraction representation."""
    if isinstance(cell_value, datetime):
        return f"{cell_value.month}/{cell_value.day}"
    return cell_value




def process_assignments_from_spreadsheet(file):
    workbook = openpyxl.load_workbook(file)
    sheet = workbook.active

    data = []
    for row in sheet.iter_rows(min_row=1, values_only=True):
        question = row[0]

        if row[1] is not None:
            try:
                num_options = int(row[1])
            except ValueError:
                num_options = 0

            # Determine the index for the marking guide based on the number of options
            marking_guide_index = 2 + num_options
            marking_guide = row[marking_guide_index] if marking_guide_index < len(row) and row[marking_guide_index] is not None else None

            # For free text questions
            if num_options == 0 or num_options == 1:
                data.append({
                    'question': question,
                    'question_type': 'free_text',
                    'marking_guide': marking_guide
                })

            # For true/false questions
            elif num_options == 2:
                answer_options = [{'answer_option': value_to_fraction(answer), 'correct_flag': False} for answer in row[2:4]]

                # Set the first option as the correct answer by default
                answer_options[0]['correct_flag'] = True

                data.append({
                    'question': question,
                    'question_type': 'true/false',
                    'answer_options': answer_options,
                    'marking_guide': marking_guide
                })

            # For questions with multiple options
            else:
                answer_options = [{'answer_option': value_to_fraction(answer), 'correct_flag': False} for answer in row[2:2 + num_options]]

                # Set the first option as the correct answer by default
                answer_options[0]['correct_flag'] = True

                data.append({
                    'question': question,
                    'question_type': 'options',
                    'answer_options': answer_options,
                    'marking_guide': marking_guide
                })

    return data




def is_verified_school_member(slate_token:str, school)->bool:
    slate_validation_url = f"{config('SLATE_BASE_URL')}/schools/books_app/school/{school}/verify/"

    headers = {
        "Authorization": f"Bearer {slate_token}"
    }

    response = requests.get(slate_validation_url, headers=headers)
    if response.status_code != 200:
        return False
    
    if response.json()["status_code"] != 200:
        return False
    
    return True