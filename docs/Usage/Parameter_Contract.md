# Parameter Contract

`flask-openapi` uses reserved view function parameter names to decide where request data comes from. These names are part of the public contract and should not be renamed.

## Reserved parameter names

| Name | Source | Expected annotation |
|---|---|---|
| `header` | `request.headers` | `pydantic.BaseModel` subclass |
| `cookie` | `request.cookies` | `pydantic.BaseModel` subclass |
| `path` | Flask URL variables | `pydantic.BaseModel` subclass |
| `query` | `request.args` | `pydantic.BaseModel` subclass |
| `form` | `request.form` and `request.files` | `pydantic.BaseModel` subclass |
| `body` | JSON request body | `pydantic.BaseModel` subclass |

A view function may declare any subset of these names.

```python
from pydantic import BaseModel

from flask_openapi import OpenAPI


class BookPath(BaseModel):
    bid: int


class BookQuery(BaseModel):
    keyword: str | None = None


app = OpenAPI(__name__)


@app.get("/book/<int:bid>")
def get_book(path: BookPath, query: BookQuery):
    return {"bid": path.bid, "keyword": query.keyword}
```

## Type requirements

- Annotations must be `pydantic.BaseModel` subclasses.
- Plain `dict`, `str`, or arbitrary classes are not parsed by this contract.
- `list` fields under `query` and `form` are read with `getlist()`.
- `FileStorage` fields under `form` are read from `request.files`.
- Optional fields are supported with `X | None`.

## Aliases and `populate_by_name`

Field aliases are honored. When `populate_by_name` is enabled, both the alias and the field name are accepted.

```python
from pydantic import BaseModel, ConfigDict, Field


class BookQuery(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    page_size: int = Field(alias="pageSize")
```

## Path parameters

Path parameters are validated from Flask's URL variables. After validation, the matched field names are removed from Flask kwargs so they are not passed to the view function twice.

Do not use a custom kwarg name that overlaps with a path model field.

## Delayed validation

By default, request validation happens before the user function runs. Use `@validate_request()` when validation should happen inside the function, for example after an authorization decorator.

```python
from flask_openapi import validate_request


@app.get("/book")
@validate_request()
def get_book(query: BookQuery):
    # Validation is triggered inside this function, not by the route wrapper.
    ...
```

Custom kwargs injected by decorators are preserved and passed to the final function.

## Validation errors

Validation failures call `current_app.validation_error_callback` and abort with the configured status, `422` by default. See [Specification.md](Specification.md#validation-error) for customization.

## See also

- [Core Concepts](../Core_Concepts.md)
- [Request.md](Request.md)
- [Response.md](Response.md)
