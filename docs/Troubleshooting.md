# Troubleshooting

Common setup and behavior issues, with the checks that usually resolve them.

## The documentation UI is blank

`flask-openapi` does not bundle a UI by default. Install at least one UI plugin:

```bash
pip install -U 'flask-openapi[swagger]'
```

Or install all supported UIs:

```bash
pip install -U 'flask-openapi[swagger,redoc,rapidoc,rapipdf,scalar,elements]'
```

If `doc_ui=False` was passed to `OpenAPI`, `APIBlueprint`, `APIView`, or an endpoint, documentation generation is intentionally disabled for that scope. See [Configuration Precedence](Usage/Configuration_Precedence.md).

## `/openapi/openapi.json` is missing

Check the following:

- `doc_ui` is not set to `False` on the application.
- The path is not overridden with `doc_prefix` or `doc_url`.
- A blueprint or endpoint with `doc_ui=False` was not expected to be documented.

The defaults are `doc_prefix="/openapi"` and `doc_url="/openapi.json"`.

## `flask openapi` cannot find the application

Use Flask's application discovery syntax:

```bash
flask --app hello:app openapi
```

Here `hello` is the module and `app` is the `OpenAPI` instance. See the Flask CLI documentation on application discovery for more forms.

## YAML export fails

YAML export requires the optional `pyyaml` package:

```bash
pip install flask-openapi[yaml]
```

## Async views fail

Install `asgiref` and run the app under a WSGI/ASGI setup that supports Flask async views:

```bash
pip install flask-openapi[async]
```

See Flask's documentation on async and await for runtime constraints.

## Validation errors return 422

This is the default. Customize `validation_error_status`, `validation_error_model`, and `validation_error_callback` on `OpenAPI`. See [Specification.md](Usage/Specification.md#validation-error).

## An endpoint does not appear in the OpenAPI document

Check the following:

- `doc_ui=False` was not passed to the application, blueprint, view, or endpoint.
- The blueprint was registered with `register_api()`, not only `register_blueprint()`.
- The API view was registered with `register_api_view()`.
- Nested blueprints were registered with `register_api()` on the parent blueprint.

## Path parameters are missing from the view function

Path parameters are consumed from Flask kwargs after validation. Access them through the `path` model:

```python
from pydantic import BaseModel

from flask_openapi import OpenAPI


class BookPath(BaseModel):
    bid: int


app = OpenAPI(__name__)


@app.get("/book/<int:bid>")
def get_book(path: BookPath):
    return {"bid": path.bid}
```

## Documentation examples fail after an upgrade

- Use Pydantic v2 methods: `model_dump()` and `model_dump_json()`.
- Use keyword arguments for `APIView` options, such as `APIView(url_prefix="/api")`.
- Use `APIBlueprint("name", __name__)`, not only `__name__`.
- Compare the example with the signatures in `docs/Reference/` if it still fails.
