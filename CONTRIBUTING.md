# Contributing Guide

Thank you for your interest in contributing to the Image Manipulation API! This guide will help you understand the project structure and contribution process.

## 🏗️ Architecture Overview

This project follows **Clean Architecture** principles with clear separation of concerns:

```
┌─────────────────────────────────────────────────┐
│                   HTTP Layer                     │
│              (FastAPI Routes)                    │
│         app/api/routes/*.py                      │
└────────────────┬────────────────────────────────┘
                 │ Thin controllers
                 │ Only HTTP concerns
                 ▼
┌─────────────────────────────────────────────────┐
│               Service Layer                      │
│           (Business Logic)                       │
│         app/services/*.py                        │
└────────────────┬────────────────────────────────┘
                 │ Orchestration
                 │ Validation
                 ▼
┌─────────────────────────────────────────────────┐
│             Converter Layer                      │
│         (Strategy Pattern)                       │
│      app/services/converters/*.py                │
└────────────────┬────────────────────────────────┘
                 │ Format-specific logic
                 │ Image processing
                 ▼
┌─────────────────────────────────────────────────┐
│          External Libraries                      │
│     (Pillow, CairoSVG, etc.)                    │
└─────────────────────────────────────────────────┘
```

## 🎯 Design Principles

When contributing, please adhere to these principles:

### 1. Single Responsibility Principle (SRP)

Each module/class should have one reason to change.

**✅ Good:**

```python
class ImageValidator:
    """Only validates image inputs."""
    def validate_file_size(self, size: int): ...
    def validate_format(self, format: str): ...
```

**❌ Bad:**

```python
class ImageProcessor:
    """Does too many things."""
    def validate_input(self): ...
    def convert_image(self): ...
    def save_to_disk(self): ...
    def send_email_notification(self): ...
```

### 2. Open/Closed Principle (OCP)

Open for extension, closed for modification.

**✅ Good:** Adding a new format converter

```python
class PDFConverter(ImageConverter):
    """Extends without modifying base."""
    def can_handle(self, source, target):
        return ImageFormat.PDF in (source, target)

    def convert(self, image_data, ...):
        # PDF-specific logic
```

Then register in `ImageService`:

```python
self._converters.append(PDFConverter())
```

**❌ Bad:** Modifying existing converters

```python
# Don't do this
class RasterConverter:
    def convert(self, ...):
        if format == PDF:  # ❌ Modifying existing code
            # PDF logic
```

### 3. Dependency Inversion Principle (DIP)

Depend on abstractions, not concretions.

**✅ Good:**

```python
class ImageService:
    def __init__(self):
        self._converters: list[ImageConverter] = [...]  # Abstract
```

**❌ Bad:**

```python
class ImageService:
    def __init__(self):
        self.raster_converter = RasterConverter()  # Concrete
        self.svg_converter = SVGConverter()
```

## 📝 Contribution Workflow

### 1. Setting Up Development Environment

```bash
# Fork and clone the repository
git clone https://github.com/your-username/image-api.git
cd image-api

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest pytest-asyncio pytest-cov black isort mypy

# Create your feature branch
git checkout -b feature/your-feature-name
```

### 2. Making Changes

#### Code Style

We use **Black** for formatting and **isort** for import sorting:

```bash
# Format code
black app/ tests/

# Sort imports
isort app/ tests/

# Type checking
mypy app/
```

#### Naming Conventions

- **Files**: `snake_case.py`
- **Classes**: `PascalCase`
- **Functions/Variables**: `snake_case`
- **Constants**: `UPPER_SNAKE_CASE`
- **Private members**: `_leading_underscore`

#### Documentation

All public functions/classes should have docstrings:

```python
def convert_image(
    self,
    image_data: bytes,
    source_format: ImageFormat,
    target_format: ImageFormat
) -> BytesIO:
    """
    Convert image from source format to target format.

    This method orchestrates the conversion process by selecting
    the appropriate converter and executing the transformation.

    Args:
        image_data: Raw image bytes to convert
        source_format: Source image format enum value
        target_format: Target image format enum value

    Returns:
        BytesIO containing the converted image data

    Raises:
        ValidationError: If input validation fails
        ConversionError: If conversion process fails

    Example:
        >>> service = ImageService()
        >>> with open('image.png', 'rb') as f:
        ...     data = f.read()
        >>> result = service.convert_image(
        ...     data, ImageFormat.PNG, ImageFormat.WEBP
        ... )
    """
    # Implementation
```

### 3. Writing Tests

All new features must include tests. We aim for >80% coverage.

```python
# tests/test_your_feature.py
import pytest
from app.services.your_service import YourService


class TestYourFeature:
    """Test suite for your feature."""

    @pytest.fixture
    def service(self):
        """Provide service instance for tests."""
        return YourService()

    def test_basic_functionality(self, service):
        """Should perform basic operation correctly."""
        result = service.do_something()
        assert result == expected_value

    def test_error_handling(self, service):
        """Should handle errors appropriately."""
        with pytest.raises(YourException):
            service.do_invalid_operation()
```

Run tests:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_your_feature.py -v
```

### 4. Committing Changes

Write clear, descriptive commit messages:

```bash
# Good commit messages
git commit -m "feat: add AVIF format support to raster converter"
git commit -m "fix: handle alpha channel in JPEG conversion"
git commit -m "docs: update API usage examples"
git commit -m "test: add integration tests for batch conversion"

# Commit message format
<type>: <subject>

<body (optional)>

<footer (optional)>
```

**Commit types:**

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding/updating tests
- `chore`: Maintenance tasks

### 5. Submitting Pull Request

1. **Push your changes**

   ```bash
   git push origin feature/your-feature-name
   ```

2. **Create Pull Request** on GitHub with:

   - Clear title describing the change
   - Detailed description of what and why
   - Reference any related issues
   - Screenshots/examples if applicable

3. **PR Checklist:**
   - [ ] Code follows style guidelines
   - [ ] All tests pass
   - [ ] New tests added for new features
   - [ ] Documentation updated
   - [ ] No breaking changes (or documented)
   - [ ] Commits are clean and descriptive

## 🎨 Adding New Features

### Adding a New Image Format

**Example: Adding GIF support**

1. **Update enum** (`app/core/enums.py`):

```python
class ImageFormat(str, Enum):
    # ... existing formats ...
    GIF = "gif"
```

2. **Update converter** (`app/services/converters/raster_converter.py`):

```python
PILLOW_FORMAT_MAP = {
    # ... existing mappings ...
    ImageFormat.GIF: "GIF",
}
```

3. **Add MIME type** (`app/api/routes/conversion.py`):

```python
mime_map = {
    # ... existing mappings ...
    ImageFormat.GIF: "image/gif",
}
```

4. **Write tests**:

```python
def test_convert_png_to_gif(self, service, sample_png):
    result, _ = service.convert_image(
        image_data=sample_png,
        source_format=ImageFormat.PNG,
        target_format=ImageFormat.GIF
    )
    assert result.getvalue()  # Has content
```

5. **Update documentation** (README.md, API docs)

### Adding a New Converter Type

**Example: Adding PDF converter**

1. **Create converter** (`app/services/converters/pdf_converter.py`):

```python
from .base import ImageConverter

class PDFConverter(ImageConverter):
    def can_handle(self, source_format, target_format):
        return (source_format == ImageFormat.PDF or
                target_format == ImageFormat.PDF)

    def convert(self, image_data, source_format, target_format, **kwargs):
        # Implementation using PyPDF2, pdf2image, etc.
        pass
```

2. **Register converter** (`app/services/image_service.py`):

```python
from app.services.converters.pdf_converter import PDFConverter

class ImageService:
    def __init__(self):
        self._converters = [
            RasterConverter(),
            SVGConverter(),
            PDFConverter(),  # Add new converter
        ]
```

3. **Add dependencies** (`requirements.txt`):

```
PyPDF2==3.0.0
pdf2image==1.16.3
```

4. **Write comprehensive tests**

### Adding a New Endpoint

1. **Create route** (`app/api/routes/your_feature.py`):

```python
from fastapi import APIRouter

router = APIRouter(prefix="/your-feature", tags=["YourFeature"])

@router.post("/")
async def your_endpoint():
    """Endpoint description."""
    # Implementation
```

2. **Register route** (`main.py`):

```python
from app.api.routes import your_feature

app.include_router(your_feature.router)
```

3. **Add request/response schemas** (`app/schemas/requests.py`)

4. **Write integration tests**

## 🐛 Bug Reports

When reporting bugs, include:

1. **Description**: Clear description of the issue
2. **Steps to Reproduce**: Exact steps to reproduce the bug
3. **Expected Behavior**: What should happen
4. **Actual Behavior**: What actually happens
5. **Environment**: Python version, OS, dependencies
6. **Logs/Screenshots**: Relevant error messages or screenshots

## ❓ Questions?

- Check existing issues and discussions
- Review the README.md and API documentation
- Ask in GitHub Discussions

## 📜 Code of Conduct

- Be respectful and constructive
- Welcome newcomers
- Focus on the code, not the person
- Give credit where it's due

## 🙏 Recognition

Contributors will be recognized in:

- README.md Contributors section
- Release notes
- GitHub contributors page

Thank you for contributing! 🎉
