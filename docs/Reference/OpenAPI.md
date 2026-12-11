# OpenAPI

`OpenAPI` is a `Flask` subclass that owns routes, the OpenAPI document, the documentation UI, and the `flask openapi` CLI command.

## Minimal example

```python
from flask_openapi import Info, OpenAPI

app = OpenAPI(__name__, info=Info(title="Book API", version="1.0.0"))


@app.get("/book")
def get_books():
    return {"books": []}
```

By default, the specification is served at `/openapi/openapi.json` and the documentation UI at `/openapi/`.

## See also

- [Core Concepts](../Core_Concepts.md)
- [Configuration Precedence](../Usage/Configuration_Precedence.md)
- [Specification](../Usage/Specification.md)

::: flask_openapi.OpenAPI
