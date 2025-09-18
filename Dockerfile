# Base image
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install uv globally
RUN pip install --no-cache-dir uv

# Copy project files
COPY . .

# Install dependencies from requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Default command
CMD ["uv", "run", "mcp", "run", "mcp_server.py"]
