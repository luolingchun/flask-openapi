# Models

The `flask_openapi.models` package contains Pydantic models that represent OpenAPI 3.2.0 objects, plus a few helper models such as `FileStorage` and `ValidationErrorModel`.

Most users do not need to instantiate these models directly. Pass them to `OpenAPI`, `APIBlueprint`, `APIView`, or route decorators.

## Common models

| Model | Common use |
|---|---|
| `Info` | API title and version. |
| `Tag` | Group operations in documentation. |
| `Server` | Declare target servers. |
| `SecurityScheme` | Define authentication mechanisms. |
| `RequestBody` | Customize request body content types. |
| `Response` | Describe a response object. |
| `Schema` | Represent a JSON/OpenAPI schema. |
| `ValidationErrorModel` | Describe the default validation error response. |

## Example

```python
from flask_openapi import Info, OpenAPI, Server, Tag

info = Info(title="Book API", version="1.0.0")
book_tag = Tag(name="book", description="Book operations")
server = Server(url="https://api.example.com")

app = OpenAPI(__name__, info=info, servers=[server])


@app.get("/book", tags=[book_tag])
def get_books():
    return {"books": []}
```

## See also

- [Specification](../Usage/Specification.md)
- [Request](../Usage/Request.md)
- [Response](../Usage/Response.md)

::: flask_openapi.models.OpenAPISpec

::: flask_openapi.models.OAuthConfig

::: flask_openapi.models.Callback

::: flask_openapi.models.Components

::: flask_openapi.models.Contact

::: flask_openapi.models.Discriminator

::: flask_openapi.models.Encoding

::: flask_openapi.models.Example

::: flask_openapi.models.ExternalDocumentation

::: flask_openapi.models.FileStorage

::: flask_openapi.models.Header

::: flask_openapi.models.Info

::: flask_openapi.models.License

::: flask_openapi.models.Link

::: flask_openapi.models.MediaType

::: flask_openapi.models.OAuthFlow

::: flask_openapi.models.OAuthFlows

::: flask_openapi.models.Operation

::: flask_openapi.models.Parameter

::: flask_openapi.models.ParameterInType

::: flask_openapi.models.PathItem

::: flask_openapi.models.Paths

::: flask_openapi.models.Reference

::: flask_openapi.models.RequestBody

::: flask_openapi.models.Response

::: flask_openapi.models.Responses

::: flask_openapi.models.Schema

::: flask_openapi.models.SecurityRequirement

::: flask_openapi.models.SecurityScheme

::: flask_openapi.models.Server

::: flask_openapi.models.ServerVariable

::: flask_openapi.models.StyleValues

::: flask_openapi.models.Tag

::: flask_openapi.models.ValidationErrorModel

::: flask_openapi.models.XML
