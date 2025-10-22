# Dockerfile
FROM tiangolo/uvicorn-gunicorn-fastapi:python3.10

# set working directory
WORKDIR /app

# copy requirements and install
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# copy app code
COPY . /app

# (OPTIONAL) set env defaults
ENV PORT 8000
ENV PYTHONUNBUFFERED=1

# The base image expects your app at /app/main.py (ASGI app: main:app),
# which matches how we run uvicorn earlier.
