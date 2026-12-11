# Configuration Precedence

`flask-openapi` supports app-level, blueprint/view-level, and endpoint-level configuration. The merge rule depends on the option.

## General rule

```text
endpoint / view method
    > APIBlueprint / APIView
        > OpenAPI application
```

A value set closer to the endpoint usually wins. Some options are merged instead of overwritten.

## Option matrix

| Option | App level | Blueprint/View level | Endpoint level | Merge behavior |
|---|---|---|---|---|
| `responses` | `responses=` | `abp_responses=` / `view_responses=` | `responses=` | Dictionaries are merged; endpoint keys win. |
| `security` | `security_schemes=` | `abp_security=` / `view_security=` | `security=` | Lists are concatenated. |
| `tags` | no | `abp_tags=` / `view_tags=` | `tags=` | Lists are combined and deduplicated by tag name. |
| `doc_ui` | `doc_ui=` | `doc_ui=` | `doc_ui=` | `False` at any level disables documentation for that scope. |
| `validate_response` | `validate_response=` | `validate_response=` | `validate_response=` | Endpoint value wins if set. |
| `operation_id` | `operation_id_callback=` | `operation_id_callback=` | `operation_id=` | Explicit endpoint ID wins; otherwise a callback generates one. |
| `openapi_extensions` | `openapi_extensions=` | `openapi_extensions=` | `openapi_extensions=` | App-level extensions are top-level; endpoint extensions live on the operation. |
| `validation_error_*` | constructor arguments | no | no | App-level only. |
| `validate_response_callback` | constructor argument | no | no | App-level only. |

## Example

```python
from pydantic import BaseModel

from flask_openapi import APIBlueprint, Info, OpenAPI, Tag


class ErrorResponse(BaseModel):
    message: str


app = OpenAPI(
    __name__,
    info=Info(title="Book API", version="1.0.0"),
    responses={404: None},
)

api = APIBlueprint(
    "book",
    __name__,
    url_prefix="/api",
    abp_responses={401: ErrorResponse},
    abp_tags=[Tag(name="book")],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@api.get("/book", responses={403: ErrorResponse})
def get_books():
    return {"books": []}


app.register_api(api)
```

In this example, `/book` has both the global `404` response and the blueprint/view/endpoint responses according to the merge rules.

## `doc_ui`

`doc_ui=False` disables documentation collection for the scope where it is set:

- On `OpenAPI`, it disables the documentation blueprint.
- On `APIBlueprint` or `APIView`, it skips operation collection for that group.
- On an endpoint, it excludes that operation from the generated document.

## `validate_response`

Response validation is disabled by default. Enable it at the desired level with `validate_response=True`. An endpoint-level value overrides the higher-level value.

## See also

- [Core Concepts](../Core_Concepts.md)
- [Route_Operation.md](Route_Operation.md)
- [Response.md](Response.md)
