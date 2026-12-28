
# Use the official lightweight Python image.
# https://hub.docker.com/_/python
FROM python:3.12-slim

# Allow statements and log messages to immediately appear in the logs
ENV PYTHONUNBUFFERED True

# Copy local code to the container image.
ENV APP_HOME /app
WORKDIR $APP_HOME
COPY . ./

# Install production dependencies.
RUN pip install --no-cache-dir -r requirements.txt

# Run the web service on container startup with gunicorn: one worker process
# and 8 threads. Keep one worker: the review cache lives in process memory.
# PORT comes from fly.toml. Timeout 0 disables gunicorn's worker timeout.
CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 0 main:app
