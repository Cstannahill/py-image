"""
Tests for image conversion functionality.

This demonstrates the testing structure. The modular architecture makes
testing straightforward - each layer can be tested independently.
"""

import pytest
from io import BytesIO
from PIL import Image
from app.core.enums import ImageFormat
from app.core.exceptions import ValidationError, ConversionError
from app.services.image_service import ImageService
from app.services.validators import ImageValidator


class TestImageValidator:
    """Test suite for validation logic."""

    def test_validate_file_size_accepts_small_files(self):
        """Should accept files under the limit."""
        validator = ImageValidator()
        # Should not raise
        validator.validate_file_size(1_000_000)  # 1MB

    def test_validate_file_size_rejects_large_files(self):
        """Should reject files over the limit."""
        validator = ImageValidator()
        with pytest.raises(Exception):  # FileSizeExceededError
            validator.validate_file_size(100_000_000)  # 100MB

    def test_validate_format_combination_rejects_same_format(self):
        """Should reject conversion to same format."""
        validator = ImageValidator()
        with pytest.raises(ValidationError):
            validator.validate_format_combination(ImageFormat.PNG, ImageFormat.PNG)

    def test_validate_quality_parameter_rejects_for_lossless(self):
        """Should reject quality parameter for lossless formats."""
        validator = ImageValidator()
        with pytest.raises(ValidationError):
            validator.validate_quality_parameter(85, ImageFormat.PNG)

    def test_validate_quality_parameter_accepts_for_lossy(self):
        """Should accept quality parameter for lossy formats."""
        validator = ImageValidator()
        # Should not raise
        validator.validate_quality_parameter(85, ImageFormat.JPEG)


class TestImageService:
    """Test suite for image service orchestration."""

    @pytest.fixture
    def service(self):
        """Provide ImageService instance for tests."""
        return ImageService()

    @pytest.fixture
    def sample_png(self):
        """Create a simple PNG image for testing."""
        img = Image.new("RGB", (100, 100), color="red")
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer.getvalue()

    def test_detect_format_png(self, service, sample_png):
        """Should correctly detect PNG format."""
        detected = service.detect_format(sample_png)
        assert detected == ImageFormat.PNG

    def test_convert_png_to_jpeg(self, service, sample_png):
        """Should successfully convert PNG to JPEG."""
        result, filename = service.convert_image(
            image_data=sample_png,
            source_format=ImageFormat.PNG,
            target_format=ImageFormat.JPEG,
            quality=85,
        )

        assert filename == "converted.jpeg"
        assert result.getvalue()  # Has content

        # Verify output is valid JPEG
        img = Image.open(result)
        assert img.format == "JPEG"

    def test_convert_with_resize(self, service, sample_png):
        """Should resize image during conversion."""
        result, _ = service.convert_image(
            image_data=sample_png,
            source_format=ImageFormat.PNG,
            target_format=ImageFormat.PNG,
            width=50,
        )

        img = Image.open(result)
        assert img.size == (50, 50)  # Aspect ratio maintained

    def test_convert_rejects_same_format(self, service, sample_png):
        """Should reject conversion to same format."""
        with pytest.raises(ValidationError):
            service.convert_image(
                image_data=sample_png,
                source_format=ImageFormat.PNG,
                target_format=ImageFormat.PNG,
            )


# Example of how to test routes (requires more setup)
"""
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_convert_endpoint():
    # Create test image
    img = Image.new('RGB', (100, 100), color='blue')
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    # Make request
    response = client.post(
        "/convert/",
        files={"file": ("test.png", buffer, "image/png")},
        data={"target_format": "jpeg", "quality": "85"}
    )
    
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"
"""

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
