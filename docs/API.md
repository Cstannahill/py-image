# API Reference

This document summarizes the HTTP interface implemented by the current FastAPI application.

Base URL for local development:

```text
http://localhost:8000
```

Interactive OpenAPI documentation is available at `/docs` and `/redoc` when the server is running.

## Authentication

Protected application routes currently use a shared API key model:

- `POST /convert/`, `POST /convert/batch`, and `GET /convert/formats` require `X-API-Key`
- `POST /enhance/` and `POST /enhance/resize/` also require `X-API-Key`
- `GET /health` does not require authentication

Header format:

```text
X-API-Key: <server-api-key>
```

If the key is missing, the server returns `401`. If the key is present but incorrect, the server returns `403`.

## Endpoints

## `GET /`

Returns a short service description, version, and route summary.

Example response:

```json
{
  "message": "Welcome to Image Manipulation API",
  "version": "1.0.0",
  "documentation": {
    "interactive": "/docs",
    "redoc": "/redoc"
  },
  "endpoints": {
    "health": "/health",
    "convert_single": "/convert/",
    "convert_batch": "/convert/batch",
    "list_formats": "/convert/formats",
    "enhance": "/enhance/",
    "enhance_and_resize": "/enhance/resize/"
  }
}
```

## `GET /health`

Returns basic health metadata.

Example response:

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "environment": "development"
}
```

## `POST /convert/`

Converts one uploaded image to another format.

### Multipart form fields

- `file`: required upload
- `target_format`: required enum value
- `quality`: optional, `1-100`, only valid for JPEG, JPG, WebP, and AVIF output
- `width`: optional positive integer
- `height`: optional positive integer
- `dpi`: optional positive integer, only valid when converting from SVG to raster
- `scale`: optional positive float, only valid when converting from SVG to raster

### Notes

- Conversion to the same normalized format is rejected.
- If both `width` and `height` are supplied, the validator enforces an upper pixel limit.
- `dpi` and `scale` are rejected for non-SVG source images.

### Example

```bash
curl -X POST http://localhost:8000/convert/ \
  -H "X-API-Key: your-api-key" \
  -F "file=@image.png" \
  -F "target_format=jpeg" \
  -F "quality=85" \
  -o converted.jpeg
```

### Response

Successful responses stream the converted file and include a `Content-Disposition` attachment header.

## `POST /convert/batch`

Converts multiple uploaded files to one target format and returns a ZIP archive.

### Multipart form fields

- `files`: one or more uploaded files
- `target_format`: required enum value
- `quality`: optional, `1-100`
- `preserve_names`: optional boolean, defaults to `true`

### Example

```bash
curl -X POST http://localhost:8000/convert/batch \
  -H "X-API-Key: your-api-key" \
  -F "files=@image1.png" \
  -F "files=@image2.jpg" \
  -F "target_format=webp" \
  -F "quality=80" \
  -o converted_images.zip
```

## `GET /convert/formats`

Returns a categorized list of supported formats and conversion notes.

The current list is derived from the route implementation and includes:

- raster: png, jpeg, webp, avif, tiff, bmp, ico, heic
- vector: svg

Alias handling is documented in the response for `jpg`, `tif`, and `heif`.

## `POST /enhance/`

Enhances an uploaded image with RealESRGAN and returns a PNG.

### Multipart form fields

- `file`: required upload

### Behavior

- request content type must begin with `image/`
- file size is limited by `max_enhancement_file_size`
- output is returned as PNG
- response headers include original and enhanced dimensions

### Example

```bash
curl -X POST http://localhost:8000/enhance/ \
  -H "X-API-Key: your-api-key" \
  -F "file=@photo.jpg" \
  -o enhanced.png
```

## `POST /enhance/resize/`

Enhances an image, then resizes the result.

### Accepted resize inputs

You must supply exactly one of:

- `target_size`
- `scale_factor`
- both `width` and `height`

### Multipart form fields

- `file`: required upload
- `target_size`: optional integer
- `scale_factor`: optional float
- `width`: optional integer
- `height`: optional integer

### Example

```bash
curl -X POST http://localhost:8000/enhance/resize/ \
  -H "X-API-Key: your-api-key" \
  -F "file=@photo.jpg" \
  -F "width=1200" \
  -F "height=800" \
  -o enhanced_resized.png
```

## Supported Formats

The internal `ImageFormat` enum currently includes:

- `png`
- `jpeg`
- `jpg`
- `webp`
- `avif`
- `tiff`
- `tif`
- `ico`
- `heic`
- `heif`
- `bmp`
- `svg`

## Error Behavior

The app defines a custom exception hierarchy for conversion-related errors and returns JSON error payloads for those cases.

Typical failure cases include:

- unsupported or undetected format
- oversized upload
- invalid quality setting for a lossless target
- invalid SVG-specific parameters
- identical source and target formats

Enhancement endpoints currently raise standard FastAPI `HTTPException` responses rather than the custom image API exception types used by the conversion flow.
