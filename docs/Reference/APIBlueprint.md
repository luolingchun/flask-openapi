# APIBlueprint

`APIBlueprint` extends `Flask.Blueprint` with REST decorators and OpenAPI metadata collection. Register it with `OpenAPI.register_api()` so nested paths, tags, and schemas are merged into the application specification.

## Minimal example

```python
from flask_openapi import APIBlueprint, OpenAPI

app = OpenAPI(__name__)
api = APIBlueprint("book", __name__, url_prefix="/api")


@api.get("/book")
def get_books():
    return {"books": []}


app.register_api(api)
```

## See also

- [Core Concepts](../Core_Concepts.md)
- [Route Operation](../Usage/Route_Operation.md)
- [Configuration Precedence](../Usage/Configuration_Precedence.md)

::: flask_openapi.APIBlueprint
