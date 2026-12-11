# APIView

`APIView` provides class-based routes. Use `route()` on the class and `doc()` on methods, then register the view with `OpenAPI.register_api_view()`.

## Minimal example

```python
from flask_openapi import APIView, OpenAPI

app = OpenAPI(__name__)
api_view = APIView(url_prefix="/api/v1")


@api_view.route("/book")
class BookListAPIView:
    @api_view.doc(summary="get book list")
    def get(self):
        return {"books": []}


app.register_api_view(api_view)
```

## See also

- [Core Concepts](../Core_Concepts.md)
- [Route Operation](../Usage/Route_Operation.md)
- [Configuration Precedence](../Usage/Configuration_Precedence.md)

::: flask_openapi.view.APIView
