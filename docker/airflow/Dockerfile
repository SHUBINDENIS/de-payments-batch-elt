FROM apache/airflow:2.10.5-python3.12

COPY pyproject.toml README.md /opt/airflow/repo/
COPY src /opt/airflow/repo/src

RUN pip install --no-cache-dir /opt/airflow/repo

ENV PYTHONPATH=/opt/airflow/repo/src
