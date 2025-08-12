# Use an official Python runtime as a parent image
FROM python:3.11

# Set environment variables
ENV PYTHONUNBUFFERED 1

# Set the working directory in the container
WORKDIR /app

# Copy the current directory contents into the container at /app
COPY . /app/

RUN pip install --upgrade pip
# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies from requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Make sure the port 8000 is exposed (for the Django dev server)
EXPOSE 80

# Run Django migrations and start the server 
CMD ["sh", "-c", "python manage.py migrate && python manage.py runserver 0.0.0.0:80"]
