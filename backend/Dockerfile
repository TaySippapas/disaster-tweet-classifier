FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
# CPU-only torch wheel first (the default PyPI wheel bundles CUDA and is ~10x
# larger/slower to pull); this container has no GPU access anyway.
RUN pip install --no-cache-dir torch==2.5.1 --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
