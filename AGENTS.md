# AGENTS.md

This file is for coding agents working in this repository. It describes the project structure, setup commands, test commands, and important conventions. Read it before making changes.

## Project Overview

`flask-openapi` is a lightweight API framework built on Flask:

- Uses Flask for web applications, blueprints, and routing.
- Uses Pydantic v2 for request/response validation and generates OpenAPI schemas from type annotations.
- Generates OpenAPI 3.2.0 specification documents by default.
- Supports documentation UIs through the `flask_openapi.plugins` entry point mechanism; Swagger, Redoc, RapiDoc, and other UIs are optional dependencies.
- Requires Python `>=3.11`; dependencies are managed with `uv` and `uv.lock`.

Core dependencies:

- `Flask >= 2.0`
- `pydantic >= 2.4`

## Quick Start

From the repository root, run:

```bash
uv sync
```

Run tests and checks:

```bash
uv run pytest tests
uv run ruff check flask_openapi tests examples
uv run ruff format --check flask_openapi tests examples
uv run ty check flask_openapi
uv run zensical build --strict
```

Preview documentation locally:

```bash
uv run zensical serve
```

On Windows, if running `pytest` directly instead of through `uv run`, set:

```bat
set PYTHONPATH=.
pytest tests
```

CI runs `pytest`, `ruff check`, `ruff format --check`, and `ty check` on Python 3.11, 3.12, 3.13, 3.14, and 3.15. The documentation workflow installs Zensical with pip, builds the site with `zensical build --clean`, and publishes `site/` through the official GitHub Pages actions. Before submitting changes, run at least the tests related to your changes, and preferably the full check suite.

## Git Workflow

- Before committing, sync `main` with `origin/main` (`git fetch origin main`, then `git pull --ff-only origin main`).
- Create a new branch from the updated `main`; do not commit directly on `main`.
- Commit the changes on that branch with a clear English message.

## Release Workflow

- Local release preparation is handled by `.agents/skills/release/SKILL.md`. It only edits `flask_openapi/__version__.py` and `CHANGELOG.md`, and never commits, tags, or pushes.
- Publishing runs from `.github/workflows/publish.yml` when a `v*` tag is pushed or when the workflow is manually dispatched with a tag.
- The workflow builds and publishes the package to PyPI with `uv`, then creates a GitHub Release with generated notes.

## Directory Structure

- `flask_openapi/`: Library source code.
  - `__init__.py`: Public API surface. When adding a class or function that should be public, explicitly export it here.
  - `openapi.py`: `OpenAPI(Flask)` implementation; handles application setup, documentation blueprint registration, and OpenAPI spec generation.
  - `blueprint.py`: `APIBlueprint(Blueprint)` implementation; handles function-based route decorators, nested blueprints, and spec collection.
  - `view.py`: `APIView` class-based view implementation; provides `route()` / `doc()` decorators and `register()`.
  - `endpoint.py`: Wraps user view functions into Flask view functions; handles sync/async calls, request injection, and response validation.
  - `request.py`: Request parsing and Pydantic validation for `header`, `cookie`, `path`, `query`, `form`, and `body`.
  - `utils.py`: Shared logic for schema parsing, operation ID generation, parameter parsing, response parsing, validation error responses, and response validation.
  - `models/`: Pydantic models representing OpenAPI specification objects.
  - `commands.py`: `flask openapi` CLI command for exporting specs to JSON or YAML.
  - `templates.py`, `plugins.py`: Default documentation templates and UI plugin registration logic.
  - `types.py`: Public annotation types, such as response mapping types.
- `tests/`: pytest tests. Test files are named `test_*.py` and usually cover request validation and generated OpenAPI specs.
- `examples/`: Runnable examples that can also be used as documentation material.
- `docs/`: English-only Zensical documentation. `Core_Concepts.md`, `Troubleshooting.md`, `Usage/Parameter_Contract.md`, and `Usage/Configuration_Precedence.md` are the canonical explanation pages.
- `zensical.toml`: Zensical site configuration, including navigation, theme, Markdown extensions, and plugins. The site has no language selector and no version selector.
- `docs/llms.txt`: Hidden plain-text index for LLM retrieval, published at the site root. There is no repository-root copy.
- `pyproject.toml`: Project metadata, dependency groups, ruff configuration, and hatch version configuration.
- `uv.lock`: Locked development environment dependencies.
- `.agents/skills/release/SKILL.md`: Local release-preparation skill for version bumps and changelog entries.
- `.github/workflows/`: CI, documentation publishing, package publishing/release, and stale-item workflows.

## Architecture and Key Flows

### 1. Route Registration

Function-based routes go through `APIBlueprint`:

1. `@abp.get/post/...` decorators call `_collect_openapi_info()`.
2. The decorator extracts parameter information from the function signature and Pydantic models, then writes it to `paths`, `tags`, and `components_schemas`.
3. `create_view_func()` creates the actual Flask view function.
4. At runtime, `_validate_request()` injects parsed model instances into the view function.

Class-based routes go through `APIView`:

1. `@api_view.route()` collects HTTP methods defined on the class.
2. `@api_view.doc()` generates an OpenAPI operation for a method.
3. `app.register_api_view(api_view)` registers the class and routes on the `OpenAPI` application.

### 2. Request Parameter Conventions

View function parameter names are semantic conventions and should not be changed casually:

- `header`: Request header model.
- `cookie`: Cookie model.
- `path`: Path parameter model.
- `query`: Query parameter model.
- `form`: Form/file model.
- `body`: JSON request body model.

These parameters should use `pydantic.BaseModel` subclasses as type annotations. `parse_parameters()` determines the parameter source from annotations, and `_validate_request()` populates the corresponding models at runtime. When changing request parsing logic, check both schema generation and runtime validation.

Pydantic aliases and `populate_by_name` are supported. `FileStorage` / `binary` fields in forms have dedicated handling. Path parameters are consumed from Flask kwargs by `_validate_path()` so they are not passed to the view function twice.

### 3. OpenAPI Spec Generation

`OpenAPI.api_doc` triggers `generate_spec_json()`:

- The default OpenAPI version is `3.2.0`.
- Objects such as `Info`, `Server`, `SecurityScheme`, and `Tag` are defined in `flask_openapi/models/`.
- Model schemas are generated by Pydantic `model_json_schema()` and adjusted to OpenAPI `$ref` format.
- The validation error model is added to `components.schemas`.
- `openapi_extensions` is merged into the top level of the final spec.
- By default, the spec is exposed at `/openapi/openapi.json`, and the documentation home page is `/openapi/`.

The `flask openapi` command can export the current application spec to the console or a file. YAML output depends on the optional `pyyaml` package.

### 4. Documentation UI Plugins

Documentation UIs are not hardcoded in the core library. `OpenAPI._init_doc()` reads the `flask_openapi.plugins` entry points, dynamically imports plugin classes, and calls their `register()` methods. New UI capabilities should normally be provided as plugin packages rather than added directly to the core templates.

## Coding Conventions

- Use Python 3.11+ syntax. Prefer `X | None` over `Optional[X]` in type annotations.
- Keep line length at 120. Formatting and linting are governed by ruff.
- Current ruff lint rules include `I`, `E4`, `E7`, `E9`, `F`, `Q`, and `UP045`. `F401` in `__init__.py` files is allowed because those imports are public re-exports.
- Preserve backward compatibility for public APIs. When adding a public object, update `flask_openapi/__init__.py`.
- Docstrings participate in `summary` / `description` generation: the first line becomes the summary, and the rest becomes the description. Changing a function docstring can change the generated spec.
- When changing schema behavior, parameter parsing, response validation, or error response behavior, add or update the corresponding tests under `tests/`.
- Feature changes should normally update English documentation.
- Examples should be runnable on their own. Examples that require optional dependencies should state the required extras in the file or documentation.

## Testing Conventions

- Prefer Flask's `test_client()` to verify request behavior.
- For OpenAPI spec changes, assert the generated JSON structure, such as `paths`, `components`, `tags`, and `operationId`.
- When adding edge-case behavior, prefer a focused new `test_*.py` file instead of piling unrelated assertions into an existing test.
- If a change affects async views, ensure `asgiref` is installed and run `tests/test_async.py`.
- If a change affects YAML export, ensure `pyyaml` is installed and run the relevant CLI tests.

## Common Change Entry Points

- New route parameter source or validation rule: `request.py`, `utils.py`, `tests/test_*`.
- New OpenAPI field: `models/`, `utils.py`, `tests/test_openapi.py`.
- New HTTP method support: check `utils.HTTPMethod`, `blueprint.py`, `openapi.py`, and `view.py`.
- New documentation UI template: prefer the plugin entry point mechanism; update `templates.py` and documentation only when necessary.
- New public API: implementation module + `flask_openapi/__init__.py` + documentation + tests.

## Pre-submit Checklist

1. Run relevant tests, preferably `uv run pytest tests`.
2. Run `uv run ruff check flask_openapi tests examples`.
3. Run `uv run ruff format --check flask_openapi tests examples`.
4. Run `uv run ty check flask_openapi`.
5. If documentation changed, run `uv run zensical serve` and `uv run zensical build --strict`, or at least check the Zensical configuration and links.
6. Ensure local virtual environments, build artifacts, and temporary files are not added to git.
