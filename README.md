# LaTeX to PDF Microservice

A Flask-based microservice that converts LaTeX source code to PDF files. Designed to be consumed by .NET backends or any HTTP client.

## Features

- RESTful API for LaTeX to PDF conversion
- Support for multiple LaTeX engines (pdflatex, lualatex, xelatex)
- Docker containerized for easy deployment
- CORS enabled for cross-origin requests
- Health check endpoint
- Comprehensive error handling

## API Endpoints

### Health Check
```
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "latex-to-pdf"
}
```

### Convert LaTeX to PDF
```
POST /convert
Content-Type: application/json
```

**Request Body:**
```json
{
  "latex": "\\documentclass{article}\n\\begin{document}\nHello World\n\\end{document}",
  "engine": "pdflatex"
}
```

**Parameters:**
- `latex` (required): LaTeX source code as a string
- `engine` (optional): LaTeX engine to use. Options: `pdflatex` (default), `lualatex`, `xelatex`

**Response:**
- Success: PDF file (application/pdf)
- Error: JSON with error message

**Status Codes:**
- `200`: Success - PDF returned
- `400`: Bad request - Invalid input
- `408`: Timeout - Compilation took too long
- `422`: Unprocessable entity - LaTeX compilation error
- `500`: Internal server error

## Quick Start

### Using Docker (Recommended)

1. Build the Docker image:
```bash
docker build -t latex-pdf-service .
```

2. Run the container:
```bash
docker run -p 5000:5000 latex-pdf-service
```

### Using Docker Compose

```bash
docker-compose up -d
```

### Local Development

1. Install dependencies:
```bash
pip3 install -r requirements.txt
```

2. Ensure LaTeX is installed on your system:
```bash
# Ubuntu/Debian
sudo apt-get install texlive-latex-base texlive-latex-extra

# macOS
brew install texlive
```

3. Run the application:
```bash
python3 app.py
```

The service will be available at `http://localhost:5000`

## Example Usage

### cURL
```bash
curl -X POST http://localhost:5000/convert \
  -H "Content-Type: application/json" \
  -d '{
    "latex": "\\documentclass{article}\n\\begin{document}\nHello World!\n\\end{document}",
    "engine": "pdflatex"
  }' \
  --output output.pdf
```

### Python
```python
import requests

latex_code = r"""
\documentclass{article}
\begin{document}
Hello World!
\end{document}
"""

response = requests.post(
    'http://localhost:5000/convert',
    json={
        'latex': latex_code,
        'engine': 'pdflatex'
    }
)

if response.status_code == 200:
    with open('output.pdf', 'wb') as f:
        f.write(response.content)
```

## Configuration

The service runs on port 5000 by default. You can modify this in `app.py` or use environment variables:

```bash
export FLASK_PORT=8080
```

## Error Handling

The API returns appropriate HTTP status codes and JSON error messages:

```json
{
  "error": "LaTeX compilation failed: ! Undefined control sequence."
}
```

## Docker Image Size

The Docker image includes a full TeX Live installation (~500MB). For production, consider using a minimal TeX Live installation to reduce image size.

## License

MIT
