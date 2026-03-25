# py-image

FastAPI service for image format conversion, optional resizing, and AI-based image enhancement.

This repository exposes a small HTTP API for converting between common raster formats and SVG, plus two enhancement endpoints backed by RealESRGAN. The codebase is organized as a layered FastAPI application with route handlers, services, validators, and format-specific converters.

## Highlights

- Convert between PNG, JPEG/JPG, WebP, AVIF, TIFF/TIF, BMP, ICO, HEIC/HEIF, and SVG
- Resize during conversion with width and height controls
- Batch convert multiple uploads into a ZIP archive
- Handle SVG to raster conversion with DPI and scale options
- Enhance images with RealESRGAN 4x upscaling
- Run locally with FastAPI or in Docker

## Current API Surface

Base routes currently exposed by the app:

- `GET /`
- `GET /health`
- `POST /convert/`
- `POST /convert/batch`
- `GET /convert/formats`
- `POST /enhance/`
- `POST /enhance/resize/`

Important behavior to be aware of:

- Conversion routes are protected with the `X-API-Key` header.
- Enhancement routes are protected with the same `X-API-Key` header.
- Enhancement loads or downloads the RealESRGAN model on first use if it is not already present in the configured model directory.

## Project Structure

```text
py-image/
├── app/
│   ├── api/routes/            # FastAPI route modules
│   ├── core/                  # Settings, enums, exceptions, security
│   ├── schemas/               # Pydantic models
│   └── services/              # Conversion, validation, enhancement logic
├── docs/                      # Public project documentation
├── examples/                  # Example client usage
├── tests/                     # Test suite
├── main.py                    # FastAPI application entry point
├── requirements.txt           # Base runtime dependencies
└── requirements-enhancement.txt
```

## Requirements

- Python 3.12 or newer for local development
- Cairo system libraries for SVG support
- Additional ML dependencies for enhancement endpoints

The checked-in Dockerfile now uses Python 3.12 slim, which matches the project metadata in `pyproject.toml`.

## Local Development

### 1. Create a virtual environment

```bash
python -m venv .venv
source .venv/Scripts/activate
```

On PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 2. Install base dependencies

```bash
pip install -r requirements.txt
```

### 3. Install enhancement dependencies if you need AI upscaling

```bash
pip install -r requirements-enhancement.txt
```

### 4. Configure environment variables

```bash
copy .env.example .env
```

Minimum variables worth reviewing:

- `ENVIRONMENT`
- `DEBUG`
- `PORT`
- `MAX_FILE_SIZE_MB`
- `ALLOW_ORIGINS`
- `API_KEY`
- `MODEL_DIR`

The checked-in `.env.example` includes the API key, model directory, and enhancement upload size settings needed for a complete local setup.

### 5. Run the API

```bash
uvicorn main:app --reload
```

Docs are then available at:

- `http://localhost:8000/docs`
- `http://localhost:8000/redoc`

## Quick Examples

### Health check

```bash
curl http://localhost:8000/health
```

### Convert one image

```bash
curl -X POST http://localhost:8000/convert/ \
  -H "X-API-Key: your-api-key" \
  -F "file=@input.png" \
  -F "target_format=webp" \
  -F "quality=80" \
  -o output.webp
```

### Batch convert images

```bash
curl -X POST http://localhost:8000/convert/batch \
  -H "X-API-Key: your-api-key" \
  -F "files=@first.png" \
  -F "files=@second.jpg" \
  -F "target_format=avif" \
  -F "quality=75" \
  -o converted_images.zip
```

### Enhance an image

```bash
curl -X POST http://localhost:8000/enhance/ \
  -H "X-API-Key: your-api-key" \
  -F "file=@input.jpg" \
  -o enhanced.png
```

### Enhance and resize

```bash
curl -X POST http://localhost:8000/enhance/resize/ \
  -H "X-API-Key: your-api-key" \
  -F "file=@input.jpg" \
  -F "width=1024" \
  -F "height=768" \
  -o enhanced_resized.png
```

## Supported Formats

The service currently recognizes these formats via `ImageFormat`:

- PNG
- JPEG and JPG
- WebP
- AVIF
- TIFF and TIF
- BMP
- ICO
- HEIC and HEIF
- SVG

For API-specific notes, request parameters, and response behavior, see [docs/API.md](/S:/Code/PythonProjects/py-image/docs/API.md).

## Docker

The repository includes a Dockerfile and a docker-compose file for containerized development.

```bash
docker compose up --build
```

Before using Docker in production, review [docs/DEPLOYMENT.md](/S:/Code/PythonProjects/py-image/docs/DEPLOYMENT.md). The current container setup is suitable as a starting point, but the healthcheck and system dependency assumptions should be reviewed in your environment.

## Testing

Run tests with the project interpreter:

```bash
.venv/Scripts/python -m pytest -q
```

At the time of this documentation refresh, test collection in this workspace fails unless Cairo is installed on the host. That affects SVG-related imports before tests execute.

## Documentation

- [docs/API.md](/S:/Code/PythonProjects/py-image/docs/API.md)
- [docs/DEPLOYMENT.md](/S:/Code/PythonProjects/py-image/docs/DEPLOYMENT.md)
- [docs/CONTRIBUTING.md](/S:/Code/PythonProjects/py-image/docs/CONTRIBUTING.md)

## Known Gaps

This README reflects the repository as it exists today, including a few implementation caveats worth surfacing publicly:

- Enhancement support depends on heavyweight ML dependencies and model download behavior.
- SVG support depends on Cairo being present in the runtime environment.
