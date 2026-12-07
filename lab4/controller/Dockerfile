FROM python:slim

RUN pip install --root-user-action=ignore --upgrade pip --no-cache-dir

WORKDIR /app

COPY requirements.txt .
RUN pip install --root-user-action=ignore -r requirements.txt --no-cache-dir

COPY controller.py .

CMD ["python", "-u", "controller.py"]
