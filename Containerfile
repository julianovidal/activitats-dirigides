FROM python:3.13-slim

WORKDIR /app

# Install uv
RUN pip install uv

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --frozen

# Install Playwright browsers and system dependencies
# We need to activate the virtual environment created by uv or use uv run
# uv creates a venv in .venv by default.
ENV PATH="/app/.venv/bin:$PATH"

RUN playwright install --with-deps chromium

# Copy application code
COPY . .

# Set environment variable for headless mode
ENV HEADLESS=true

# Run the application
CMD ["uv", "run", "python", "main.py"]
