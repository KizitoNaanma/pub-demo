import io
import os
import tempfile
import subprocess
import docx
from bs4 import BeautifulSoup
from django.utils.html import escape
import ebooklib
from ebooklib import epub
from pdfminer.high_level import extract_text_to_fp
from pdfminer.layout import LAParams
import requests
from app.models import Publisher
from io import TextIOWrapper
from decouple import config


def word_to_html_text(text):
    # Parse the text as a Word document using python-docx
    doc = docx.Document()
    for line in text.splitlines():
        doc.add_paragraph(line)

    # Extract the contents of the Word document and convert to HTML
    html = ''
    for paragraph in doc.paragraphs:
        html += escape(paragraph.text) + '<br>'
    soup = BeautifulSoup(html, 'html.parser')
    html_text = soup.prettify()
    return html_text


def convert_file_to_html_text(file):
    # Determine the file extension
    _, ext = os.path.splitext(file.name)

    # Convert the file to HTML using an appropriate tool
    if ext == '.docx' or ext == '.doc':
        # Parse the Word document using python-docx
        doc = docx.Document(file)

        # Extract the contents of the Word document and convert to HTML
        html = ''
        for paragraph in doc.paragraphs:
            html += escape(paragraph.text) + '<br>'
        soup = BeautifulSoup(html, 'html.parser')
        html_text = soup.prettify()

    elif ext == '.html' or ext == '.htm':
        # Read the contents of the HTML file and return as plain text
        with TextIOWrapper(file, encoding='utf-8') as f:
            html_text = f.read()

    elif ext == '.pdf':
        # Extract the text contents of the PDF using pdfminer
        with tempfile.NamedTemporaryFile(delete=False) as temp:
            # tempfile.NamedTemporaryFile(delete=False) as temp_out:
            with open(temp.name, 'wb') as out_file:
                extract_text_to_fp(file, out_file, laparams=LAParams())

            with open(temp.name, 'r') as in_file:
                html_text = '<br>'.join(line.strip() for line in in_file)
                
    elif ext == '.epub':
        # Extract the text contents of the EPUB using ebooklib
        with tempfile.NamedTemporaryFile(delete=False) as temp:
            # Write the contents of the InMemoryUploadedFile to a temporary file
            temp.write(file.read())

            # Pass the file path of the temporary file to the read_epub() method
            book = epub.read_epub(temp.name)
            html = ''
            for item in book.get_items():
                if item.get_type() == ebooklib.ITEM_DOCUMENT:
                    soup = BeautifulSoup(item.content, 'html.parser')
                    html += soup.get_text()
            soup = BeautifulSoup(html, 'html.parser')
            html_text = soup.prettify()
    else:
        # Unsupported file format
        raise ValueError(f'Unsupported file format: {ext}')

    return html_text


def get_publisher(user):
    # gets the publisher instance attached to a user

    _publisher = Publisher.objects.filter(users=user)

    if _publisher.exists():
        return _publisher.first()
    else:
        return None


def get_publisher_username_from_slate(slate_token:str)->(bool, str):
    slate_validation_url = f"{config('SLATE_BASE_URL')}/schools/books_app/verify_publisher/"

    headers = {
        "Authorization": f"Bearer {slate_token}"
    }

    response = requests.get(slate_validation_url, headers=headers)
    if response.status_code != 200:
        # return False and the error message
        return False, response.json()["message"]
    
    if response.json()["status_code"] != 200:
        return False, response.json()["message"]
    
    user_name = response.json()["user_name"]
    return True, user_name
        


def generate_epub(html_text: str, title: str):
    # Create a new EPUB book
    book = epub.EpubBook()

    # Set the book title
    book.set_title(title)

    # Create a new section for the HTML content
    section = epub.EpubHtml(title='Chapter 1', file_name='chapter_1.xhtml', lang='en')
    section.content = html_text

    # Add the section to the book
    book.add_item(section)

    # Create table of contents
    book.toc = (epub.Link('chapter_1.xhtml', 'Chapter 1', 'chapter_1'),)

    # Add table of contents to navigation
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    # Set the CSS style for the EPUB
    style = 'body { font-family: Times, Times New Roman, serif; }'
    nav_css = epub.EpubItem(uid="style_nav", file_name="style/nav.css", media_type="text/css", content=style)
    book.add_item(nav_css)

    # Create an in-memory buffer to store the EPUB content
    epub_buffer = io.BytesIO()

    # Write the EPUB content to the buffer
    epub.write_epub(epub_buffer, book, {})

    # Reset the buffer position to the start
    epub_buffer.seek(0)

    # Return the EPUB content as bytes
    return epub_buffer.read()