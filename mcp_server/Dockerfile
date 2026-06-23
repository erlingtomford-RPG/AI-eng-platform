FROM python:3.12-slim

RUN apt-get update && apt-get install -y \
    git docker.io curl wget \
    libnss3 libnspr4 libatk-bridge2.0-0 libdrm2 libxkbcommon0 \
    libxcomposite1 libxdamage1 libxrandr2 libgbm1 libpango-1.0-0 \
    libcairo2 libasound2 \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --upgrade pip
RUN pip install mcp[cli] psycopg2-binary redis playwright django starlette uvicorn

# Install Chromium browser for Playwright (without apt deps, they are already installed)
RUN playwright install chromium

WORKDIR /app
COPY . .
EXPOSE 3000
CMD ["python", "server.py"]
