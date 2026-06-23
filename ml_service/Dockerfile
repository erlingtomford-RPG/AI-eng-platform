FROM python:3.12-slim
RUN pip install fastapi uvicorn scikit-learn pandas python-multipart
WORKDIR /app
COPY . /app
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8001"]
