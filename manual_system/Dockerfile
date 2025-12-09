FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY manual_system.py .

# Для интерактивного ввода оставляем обычный запуск
CMD ["python", "manual_system.py"]