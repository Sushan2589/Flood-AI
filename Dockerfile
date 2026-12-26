FROM python:3.13-slim-bookworm
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 ca-certificates && apt-get clean
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --only-binary=:all: -r requirements.txt && pip check
COPY . .
RUN useradd --create-home --uid 10001 dashboard
USER dashboard
EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=8s --start-period=90s CMD python -c "import os,urllib.request; urllib.request.urlopen('http://localhost:'+os.getenv('PORT','8501')+'/_stcore/health',timeout=5)"
CMD ["sh", "-c", "python release_check.py && exec python -m streamlit run app.py --server.headless=true --server.address=0.0.0.0 --server.port=${PORT:-8501} --server.fileWatcherType=none"]
