import os
import time
import requests
import sys
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qsl
import base64
import csv
from app.models import Book, Publisher
import urllib.request
import requests
from ebooklib import epub

from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = 'Command for downloading epub files and saving them as books'

    def handle(self, *args, **options):

        # get publisher
        publisher = Publisher.objects.get(id='15301047-507f-473e-ae62-ca583c367dfe')

        # Define the path to the CSV file
        csv_path = 'app/scripts/data_file.csv'

        # Create an empty list to store the dictionaries
        data_list = []

        # Open the CSV file in read mode
        with open(csv_path, 'r') as csv_file:

            # Create a CSV reader object
            csv_reader = csv.DictReader(csv_file, delimiter=';')

            # Get the column names from the CSV file
            column_names = csv_reader.fieldnames

            # Remove any whitespace from the column names
            column_names = [name.strip() for name in column_names]

            # Loop through each row in the CSV file
            for row in csv_reader:

                # Create a dictionary for the row data
                data_dict = {}

                # Loop through each column name
                for name in column_names:

                    # Add the column name and value to the dictionary
                    data_dict[name] = row[name]

                # Add the formatted dictionary to the list
                data_list.append(data_dict)

        # Define the URL and book ID
        base_url = "https://www.africanstorybook.org/getepub.php?id="

        book_creation_data_list = []

        for book_data in data_list[:20]:

            # Parse the URL and get the ID parameter
            url_parts = urlparse(book_data.get("Link", None).replace(" ", "")) # replacing any spaces
            query = dict(parse_qsl(url_parts.query))
            book_id = query.get("id", None)
            
            # Ensure we have a book_id before proceeding
            if book_id is None:
                print(f"Skipping book {book_data.get('Name')} due to missing book id in url.")
                continue

            # The new URL to get the epub file directly
            epub_url = base_url + book_id

            # Get the EPUB file
            for _ in range(3): # try downloading the file three times
                response = requests.get(epub_url)

                # If the EPUB file is not empty, break the loop
                if len(response.content) > 0:
                    break

            # If the EPUB file is still empty after three attempts, skip this book
            if len(response.content) == 0:
                print(f"Skipping book {book_data.get('Name')} with url {epub_url} because the EPUB file is empty.")
                continue

            # Ensure the 'epub_files' directory exists
            os.makedirs('media/epub_files', exist_ok=True)

            # Write the EPUB file to disk
            epub_file_path = f'media/epub_files/{book_data.get("Name").replace(" ", "_")}.epub'
            with open(epub_file_path, 'wb') as epub_file:
                epub_file.write(response.content)

            # Create book data
            book_creation_data = {
                        'name': book_data.get("Name"),
                        'author':book_data.get('author'),
                        'illustrator':book_data.get('illustrator'),
                        'publisher':publisher,
                        'epub_file': epub_file_path.replace('media/', '', 1)
                    }

            book_creation_data_list.append(book_creation_data)


        book_models = [ Book(**data) for data in book_creation_data_list ]

        created_instances = Book.objects.bulk_create(book_models)

        print(f"created {len(created_instances)} books and saved to db")
        self.stdout.write(f"created {len(created_instances)} books and saved to db")