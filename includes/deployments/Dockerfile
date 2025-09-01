FROM python:3.10

LABEL authors="Ezekiel Victor"

# Set environment variables
ENV PIP_DISABLE_PIP_VERSION_CHECK 1
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set the working directory in the container
WORKDIR /backend

# Install the PostgreSQL client library
RUN apt-get update \
  && apt-get install -y libpq-dev wkhtmltopdf

# Copy the requirements file and install dependencies
COPY requirements.txt /backend/requirements.txt

# Install dependencies
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

# Copy the Django project code into the container
COPY . /backend

RUN chmod +x includes/deployments/scripts/dev_web_entrypoint.sh
