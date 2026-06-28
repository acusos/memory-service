FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV LITELLM_URL=http://192.168.20.116:8001/v1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
