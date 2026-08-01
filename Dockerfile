FROM python:3.10-slim

# Set the working directory inside the container
WORKDIR /app

# Copy only requirements, install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY src/ ./src/

# Create the data directory for the JSON file 
RUN mkdir -p /app/data

# Which port the app listens on
EXPOSE 8000

# Start the server when the container runs
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]