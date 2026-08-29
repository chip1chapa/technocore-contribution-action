FROM python:3.12-slim

RUN pip install --no-cache-dir \
    "technocore-client @ git+https://github.com/alwialhuda11/technocore-client.git"

COPY entrypoint.py /entrypoint.py
RUN chmod +x /entrypoint.py

ENTRYPOINT ["python", "/entrypoint.py"]