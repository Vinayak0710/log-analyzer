# Slim Python image: smallest official base that still runs our pinned version.
FROM python:3.12-slim

# /app is the app root; all paths below are relative to it.
WORKDIR /app

# Install deps first so this layer is cached and only invalidated when
# requirements.txt changes, not on every code edit.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the code now that dependencies are in place.
COPY . .

# The app binds 0.0.0.0:8000 (see app.py), so expose that port.
EXPOSE 8000

# app.py calls db.init_db() at import, so the DB schema is ready on boot.
CMD ["python", "app.py"]
