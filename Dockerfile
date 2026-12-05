# Asistente de WhatsApp del proyecto, listo para Cloud Run. Las variables de entorno están al inicio de bot/whatsapp.py.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bot/ bot/
COPY docs/privacidad.html docs/video-1min.mp4 docs/

RUN useradd --create-home app
USER app

# Cloud Run indica el puerto en la variable PORT (8080 si no hay otra)
CMD ["python", "-m", "bot.whatsapp"]
