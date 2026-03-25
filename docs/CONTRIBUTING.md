# Contributing

Thank you for contributing to `py-image`.

This project is a FastAPI service with a relatively small codebase, so the contribution standard should be straightforward: keep changes focused, keep behavior explicit, and keep documentation aligned with the implementation.

## What This Project Is

`py-image` is an API-first backend for:

- image format conversion
- optional resize operations during conversion
- batch conversion to ZIP archives
- AI-powered enhancement via RealESRGAN

The repository is organized into route handlers, services, validators, and converters. Changes should preserve that separation.

## Development Setup

### Python environment

```bash
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
```

If your work touches enhancement features:

```bash
pip install -r requirements-enhancement.txt
```

If your work touches SVG conversion, make sure Cairo is installed on the host system as well.

### Environment configuration

```bash
copy .env.example .env
```

Review local values before running the server, especially:

- `ENVIRONMENT`
- `DEBUG`
- `PORT`
- `MAX_FILE_SIZE_MB`
- `ALLOW_ORIGINS`
- `API_KEY`

### Run locally

```bash
uvicorn main:app --reload
```

## Repository Layout

```text
app/
  api/routes/         HTTP endpoints
  core/               settings, enums, exceptions, auth
  schemas/            request and response models
  services/           application logic
  services/converters format-specific implementations
tests/                automated tests
examples/             example client usage
docs/                 maintained public documentation
```

## Contribution Expectations

### Keep route handlers thin

Route modules should remain responsible for request binding, dependency injection, and HTTP response construction. Business rules belong in services or validators.

### Prefer targeted changes

Do not refactor unrelated modules as part of a feature or bug fix unless the change is required to complete the work safely.

### Preserve documented behavior or update the docs

If a change affects:

- endpoint auth requirements
- request parameters
- supported formats
- deployment expectations
- local setup requirements

update the documentation in the same change.

### Keep public docs honest

Do not describe features as production-ready if the implementation is still partial, environment-sensitive, or inconsistent across routes.

## Testing

Run the test suite with the project interpreter:

```bash
.venv/Scripts/python -m pytest -q
```

If tests fail during import with a Cairo-related error, install the required native library first. SVG support depends on that runtime dependency.

When contributing code, add or update tests when the change affects application behavior.

## Style

General expectations for this repository:

- use clear, descriptive names
- prefer small functions over deeply nested handlers
- keep comments sparse and only where they clarify non-obvious logic
- avoid adding new dependencies without a concrete need
- match the existing FastAPI and service-layer style

## Pull Requests

A good pull request for this repository should include:

- a narrow, understandable scope
- a short explanation of the behavior change
- any relevant setup or deployment impact
- documentation updates when public behavior changed

If a change has known limitations, state them directly in the PR rather than hiding them behind future work.
