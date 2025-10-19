# Image Manipulation API

A robust, production-ready REST API for image format conversion and manipulation, built with FastAPI and designed with clean architecture principles.

## 🎯 Features

- **Multi-Format Support**: Convert between PNG, JPEG, WEBP, AVIF, TIFF, ICO, BMP, HEIC, and SVG
- **Image Transformations**: Resize, adjust quality, and scale images
- **Batch Processing**: Convert multiple images in a single request
- **SVG Support**: High-quality vector-to-raster and raster-to-vector conversions
- **Clean Architecture**: Modular design with clear separation of concerns
- **Production Ready**: Comprehensive error handling, validation, and documentation

## 📁 Project Structure

```
image-api/
├── main.py                          # Minimal entry point
├── app/
│   ├── api/
│   │   ├── routes/                  # HTTP layer
│   │   │   ├── conversion.py       # Conversion endpoints
│   │   │   └── health.py           # Health check
│   │   └── dependencies.py         # Shared dependencies
│   ├── core/
│   │   ├── config.py               # Configuration management
│   │   ├── exceptions.py           # Custom exceptions
│   │   └── enums.py                # Enums (image formats)
│   ├── services/
│   │   ├── image_service.py        # Business logic orchestration
│   │   ├── converters/             # Strategy pattern converters
│   │   │   ├── base.py             # Abstract base
│   │   │   ├── raster_converter.py # Raster format handler
│   │   │   └── svg_converter.py    # SVG format handler
│   │   └── validators.py           # Input validation
│   └── schemas/
│       └── requests.py             # API contracts (Pydantic)
├── requirements.txt
├── .env.example
└── README.md
```

## 🏗️ Architecture

### Design Principles

1. **Clean Architecture**: Clear separation between HTTP, business logic, and data layers
2. **SOLID Principles**:
   - Single Responsibility: Each module has one clear purpose
   - Open/Closed: Extensible without modifying existing code
   - Dependency Inversion: High-level modules don't depend on low-level details
3. **Design Patterns**:
   - **Strategy Pattern**: Different conversion strategies for different format types
   - **Facade Pattern**: Service layer simplifies complex subsystem interactions
   - **Dependency Injection**: Loose coupling and testability

### Layer Responsibilities

- **Routes (`app/api/routes/`)**: HTTP concerns only (request/response handling)
- **Services (`app/services/`)**: Business logic and orchestration
- **Converters (`app/services/converters/`)**: Format-specific conversion implementations
- **Core (`app/core/`)**: Shared utilities, configuration, and domain types

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- pip

### Installation

1. **Clone or create the project structure**

2. **Create virtual environment**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**

   ```bash
   cp .env.example .env
   # Edit .env as needed
   ```

5. **Run the API**

   ```bash
   uvicorn main:app --reload
   ```

6. **Access documentation**
   - Interactive API docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## 📚 API Usage

### Single Image Conversion

```bash
curl -X POST "http://localhost:8000/convert/" \
  -H "X-API-Key: $API_KEY" \
  -F "file=@star3.png" \
  -F "target_format=avif" \
  -F "quality=85" \
  -F "width=1024" \
  -o converted.avif
```

### Batch Conversion

```bash
curl -X POST "http://localhost:8000/convert/batch" \
  -F "files=@image1.png" \
  -F "files=@image2.jpg" \
  -F "target_format=webp" \
  -F "quality=80" \
  -o converted.zip
```

### List Supported Formats

```bash
curl "http://localhost:8000/convert/formats"
```

## 🔧 Configuration

All configuration is managed via environment variables (see `.env.example`):

- **File Size Limits**: `MAX_FILE_SIZE_MB` (default: 50MB)
- **Quality Defaults**: Format-specific default quality values
- **SVG Settings**: DPI and scale defaults for vector conversions
- **CORS**: Configurable origin policies

## 🧪 Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests (when implemented)
pytest tests/
```

## 🎨 Extending the API

### Adding a New Image Format

1. **Update `ImageFormat` enum** (`app/core/enums.py`)
2. **Add format support to appropriate converter** (`app/services/converters/`)
3. **Update MIME type mapping** (`app/api/routes/conversion.py`)

### Adding a New Converter

1. **Create converter class** extending `ImageConverter` base class
2. **Implement `can_handle()` and `convert()` methods**
3. **Register in `ImageService.__init__()`** (`app/services/image_service.py`)

Example:

```python
class PDFConverter(ImageConverter):
    def can_handle(self, source, target):
        return source == ImageFormat.PDF or target == ImageFormat.PDF

    def convert(self, image_data, source_format, target_format, **kwargs):
        # Implementation
        pass
```

## 🔄 Integration with PDF API

This API is designed to be modular and can be integrated into your existing PDF manipulation API:

1. **Copy relevant modules** to your PDF API project
2. **Import routes** in your main application:
   ```python
   from image_api.routes import conversion
   app.include_router(conversion.router, prefix="/images")
   ```
3. **Share configuration** between APIs
4. **Reuse service layer** for combined operations (e.g., extract images from PDF, convert, re-embed)

## 📊 Performance Considerations

- **Async I/O**: FastAPI handles concurrent requests efficiently
- **Streaming Responses**: Large files are streamed, not loaded into memory
- **In-Memory Processing**: Images processed in RAM for speed (use disk buffering for very large files)
- **Compression**: Batch operations use ZIP compression to reduce transfer size

## 🔐 Security

- **File Size Validation**: Prevents DoS via oversized uploads
- **Format Validation**: Only supported formats are processed
- **Dimension Limits**: Prevents memory exhaustion from extreme resize requests
- **CORS Configuration**: Configurable origin restrictions

## 📝 Format Support Matrix

| Source → Target | PNG | JPEG | WEBP | AVIF | TIFF | SVG | Others |
| --------------- | --- | ---- | ---- | ---- | ---- | --- | ------ |
| **PNG**         | ✓   | ✓    | ✓    | ✓    | ✓    | ⚠️  | ✓      |
| **JPEG**        | ✓   | ✓    | ✓    | ✓    | ✓    | ⚠️  | ✓      |
| **WEBP**        | ✓   | ✓    | ✓    | ✓    | ✓    | ⚠️  | ✓      |
| **AVIF**        | ✓   | ✓    | ✓    | ✓    | ✓    | ⚠️  | ✓      |
| **TIFF**        | ✓   | ✓    | ✓    | ✓    | ✓    | ⚠️  | ✓      |
| **SVG**         | ✓   | ✓    | ✓    | ✓    | ✓    | ✓   | ✓      |
| **Others**      | ✓   | ✓    | ✓    | ✓    | ✓    | ⚠️  | ✓      |

✓ = Fully supported  
⚠️ = Creates embedded wrapper (not true vectorization)

## 🤝 Contributing

When contributing, follow these principles:

1. **Maintain separation of concerns**: Keep routes thin, services thick
2. **Add tests**: Include unit and integration tests for new features
3. **Update documentation**: Ensure README and API docs are current
4. **Follow naming conventions**: Clear, descriptive names for modules and functions

## 📄 License

[Specify your license here]

## 🔮 Roadmap

- [ ] Add frontend React application
- [ ] Implement true raster-to-vector tracing (potrace integration)
- [ ] Add image filters (blur, sharpen, brightness, etc.)
- [ ] Support for animated formats (GIF, APNG, animated WEBP)
- [ ] Batch job queue for large-scale conversions
- [ ] Cloud storage integration (S3, GCS)
- [ ] Authentication and API keys
- [ ] Rate limiting and usage analytics
