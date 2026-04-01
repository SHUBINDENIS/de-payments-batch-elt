FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml README.md /app/
COPY src /app/src

RUN pip install --no-cache-dir "/app[mock_api]"

ENV PYTHONPATH=/app/src

CMD ["uvicorn", "mock_api.server:app", "--host", "0.0.0.0", "--port", "8000"]
