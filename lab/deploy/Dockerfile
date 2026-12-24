# Stage 1: build the package and its dependencies
FROM python:3.13-slim AS build
WORKDIR /build
COPY requirements.txt pyproject.toml ./
RUN python -m venv /venv && /venv/bin/pip install --no-cache-dir -r requirements.txt
COPY src ./src
RUN /venv/bin/pip install --no-cache-dir --no-deps .

# Stage 2: copy only what is needed to run
FROM python:3.13-slim
RUN useradd --uid 10001 --create-home app
COPY --from=build /venv /venv
WORKDIR /app
COPY config.yaml ./
COPY sql ./sql
RUN install -d -o app out
USER 10001
ENV PATH="/venv/bin:$PATH" PYTHONUNBUFFERED=1
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request as u; u.urlopen('http://localhost:8000/health/live')"
CMD ["uvicorn", "mondaylist.service:app", "--host", "0.0.0.0", "--port", "8000"]
