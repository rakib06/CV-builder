FROM python:3.11-slim

# System deps for WeasyPrint
RUN apt-get update && apt-get install -y \    libcairo2 \    pango1.0-tools \    libpango-1.0-0 \    libgdk-pixbuf2.0-0 \    libffi-dev \    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
ENV PYTHONUNBUFFERED=1
EXPOSE 5000
CMD ["python", "app.py"]
