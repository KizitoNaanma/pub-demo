import requests
import sys
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import base64
import csv
from app.models import Book, Publisher
from ebooklib import epub


def create_epub(book_data, soup):
    book = epub.EpubBook()

    # set metadata
    book.set_identifier('id{}'.format(book_data.get("Name")))
    book.set_title(book_data.get("Name"))
    book.set_language('en')

    book.add_author(book_data.get("author"))

    # define chapter
    c1 = epub.EpubHtml(title='Chapter 1', file_name='chap_01.xhtml', lang='en')
    c1.content = str(soup)

    # add chapter
    book.add_item(c1)

    # define Table Of Contents
    book.toc = (c1,)

    # add default NCX and Nav file
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    # define CSS style
    style = 'BODY {color: white;}'
    nav_css = epub.EpubItem(uid="style_nav", file_name="style/nav.css", media_type="text/css", content=style)

    # add CSS file
    book.add_item(nav_css)

    # basic spine
    book.spine = ['nav', c1]

    # write to the file
    epub_file_path = f'media/epub_files/{book_data.get("Name").replace(" ", "_")}.epub'
    epub.write_epub(epub_file_path, book, {})

    # Return path without 'media/'
    return epub_file_path.replace('media/', '', 1)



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

        # Create a new dictionary in the desired format using the values from the data_dict
        

        # Add the formatted dictionary to the list
        data_list.append(data_dict)

sys.stdout.reconfigure(encoding='utf-8')

# Define the URL and book ID
base_url = "https://www.africanstorybook.org/"
url = base_url + "read.php?id="

book_creation_data_list = []

for book_data in data_list[:5]:

    book_url = book_data.get("Link", None)

    # Get the HTML response
    response = requests.get(book_url)

    # Parse the HTML using BeautifulSoup
    soup = BeautifulSoup(response.content, 'html.parser')

    # Prepend the base URL to the CSS reference
    for tag in soup.find_all('link'):
        if tag.get('href'):
            parsed_url = urlparse(tag['href'])
            if parsed_url.netloc == '' and not parsed_url.path.startswith('/'):
                tag['href'] = base_url + tag['href']

    # prepend the base URL to the javascript reference
    for tag in soup.find_all('script'):
        if tag.get('src'):
            parsed_url = urlparse(tag['src'])
            if parsed_url.netloc == '' and not parsed_url.path.startswith('/'):
                tag['src'] = base_url + tag['src']

    # Prepend the base URL to the background-image property
    for tag in soup.find_all(style=True):
        style = tag['style']
        new_style = ''
        while style:
            index = style.find('background-image:url(')
            if index == -1:
                new_style += style
                break
            new_style += style[:index + 21] + base_url
            style = style[index + 21:]
            if style.startswith('"') or style.startswith("'"):
                end_quote = style[0]
                style = style[1:]
                end_index = style.find(end_quote)
                if end_index == -1:
                    new_style += style
                    break
                new_style += style[:end_index + 1]
                style = style[end_index + 1:]
            else:
                end_index = style.find(')')
                if end_index == -1:
                    new_style += style
                    break
                new_style += style[:end_index]
                style = style[end_index:]
        tag['style'] = new_style

    # Convert image src to base64 and replace src attribute
    for tag in soup.find_all('img'):
        if tag.get('src'):
            parsed_url = urlparse(tag['src'])
            if parsed_url.netloc == '' and not parsed_url.path.startswith('/'):
                tag['src'] = base_url + tag['src']
                parsed_url = urlparse(tag['src'])
            if parsed_url.scheme and parsed_url.netloc:
                response = requests.get(tag['src'])
                image_data = base64.b64encode(response.content)
                tag['src'] = f"data:{response.headers['Content-Type']};base64,{image_data.decode('utf-8')}"

    # Create an epub book with the html
    epub_file_path = create_epub(book_data, soup)

    book_creation_data = {
                'name': book_data.get("Name"),
                'author':book_data.get('author'),
                'illustrator':book_data.get('illustrator'),
                'publisher':publisher,
                'epub_file': epub_file_path
            }

    book_creation_data_list.append(book_creation_data)


    book_models = [ Book(**data) for data in book_creation_data_list ]

    created_instances = Book.objects.bulk_create(book_models)

    print(f"created {len(created_instances)} books and saved to db")