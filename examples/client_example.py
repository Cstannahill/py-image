#!/usr/bin/env python3
"""
Example client for the Image Manipulation API.

This demonstrates how to interact with the API programmatically.
Run with: python examples/client_example.py
"""

import requests
from pathlib import Path
from typing import Optional


class ImageAPIClient:
    """Simple client wrapper for the Image Manipulation API."""

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()

    def convert_image(
        self,
        image_path: str,
        target_format: str,
        quality: Optional[int] = None,
        width: Optional[int] = None,
        height: Optional[int] = None,
        output_path: Optional[str] = None,
    ) -> bytes:
        """
        Convert a single image.

        Args:
            image_path: Path to input image
            target_format: Target format (e.g., 'webp', 'jpeg')
            quality: Quality for lossy formats (1-100)
            width: Target width in pixels
            height: Target height in pixels
            output_path: Where to save output (optional)

        Returns:
            Converted image bytes
        """
        url = f"{self.base_url}/convert/"

        # Prepare form data
        files = {"file": open(image_path, "rb")}

        data = {"target_format": target_format}

        if quality is not None:
            data["quality"] = quality
        if width is not None:
            data["width"] = width
        if height is not None:
            data["height"] = height

        # Make request
        response = self.session.post(url, files=files, data=data)
        response.raise_for_status()

        # Save if output path provided
        if output_path:
            Path(output_path).write_bytes(response.content)
            print(f"✅ Saved to {output_path}")

        return response.content

    def batch_convert(
        self,
        image_paths: list[str],
        target_format: str,
        quality: Optional[int] = None,
        output_zip: str = "converted.zip",
    ) -> bytes:
        """
        Convert multiple images at once.

        Args:
            image_paths: List of paths to input images
            target_format: Target format for all images
            quality: Quality for lossy formats
            output_zip: Where to save output ZIP

        Returns:
            ZIP file bytes
        """
        url = f"{self.base_url}/convert/batch"

        # Prepare files
        files = [("files", open(path, "rb")) for path in image_paths]

        data = {"target_format": target_format, "preserve_names": True}

        if quality is not None:
            data["quality"] = quality

        # Make request
        response = self.session.post(url, files=files, data=data)
        response.raise_for_status()

        # Save ZIP
        Path(output_zip).write_bytes(response.content)
        print(f"✅ Saved batch to {output_zip}")

        return response.content

    def list_formats(self) -> dict:
        """Get list of supported formats."""
        url = f"{self.base_url}/convert/formats"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()

    def health_check(self) -> dict:
        """Check API health."""
        url = f"{self.base_url}/health"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()


def main():
    """Example usage of the API client."""

    # Initialize client
    client = ImageAPIClient()

    # Check if API is healthy
    print("🔍 Checking API health...")
    health = client.health_check()
    print(f"✅ API is {health['status']} (v{health['version']})")
    print()

    # List supported formats
    print("📋 Supported formats:")
    formats = client.list_formats()
    for category, format_list in formats["supported_formats"].items():
        print(f"\n{category.upper()}:")
        for fmt in format_list:
            aliases = fmt.get("aliases", [])
            alias_str = f" (aliases: {', '.join(aliases)})" if aliases else ""
            print(f"  • {fmt['format']}: {fmt['description']}{alias_str}")
    print()

    # Example 1: Convert single image
    print("🔄 Example 1: Convert PNG to WebP with quality control")
    try:
        # Replace with your actual image path
        input_image = "test_image.png"

        if Path(input_image).exists():
            converted = client.convert_image(
                image_path=input_image,
                target_format="webp",
                quality=85,
                output_path="output.webp",
            )
            print(f"   Converted size: {len(converted):,} bytes")
        else:
            print(f"   ⚠️ {input_image} not found - skipping")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    print()

    # Example 2: Resize during conversion
    print("🔄 Example 2: Convert and resize to thumbnail")
    try:
        input_image = "test_image.png"

        if Path(input_image).exists():
            converted = client.convert_image(
                image_path=input_image,
                target_format="jpeg",
                quality=90,
                width=300,  # Will maintain aspect ratio
                output_path="thumbnail.jpeg",
            )
            print(f"   Thumbnail size: {len(converted):,} bytes")
        else:
            print(f"   ⚠️ {input_image} not found - skipping")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    print()

    # Example 3: Batch conversion
    print("🔄 Example 3: Batch convert multiple images")
    try:
        image_files = ["image1.png", "image2.jpg", "image3.png"]

        existing_files = [f for f in image_files if Path(f).exists()]

        if existing_files:
            client.batch_convert(
                image_paths=existing_files,
                target_format="avif",
                quality=80,
                output_zip="batch_converted.zip",
            )
        else:
            print("   ⚠️ No test images found - skipping")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    print()

    print("✨ Examples complete!")


if __name__ == "__main__":
    main()
