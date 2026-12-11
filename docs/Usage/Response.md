## responses

If you want to generate **Schemas**, pass the **`responses`**.

```python hl_lines="13"
class BookBodyWithID(BaseModel):
    bid: int = Field(..., description='book id')
    age: int | None = Field(None, ge=2, le=4, description='Age')
    author: str = Field(None, min_length=2, max_length=4, description='Author')


class BookResponse(BaseModel):
    code: int = Field(0, description="status code")
    message: str = Field("ok", description="exception information")
    data: BookBodyWithID


@app.get('/book/<int:bid>', 
         tags=[book_tag], 
         responses={
             200: BookResponse, 
             201: {"content": {"text/csv": {"schema": {"type": "string"}}}}
         })
def get_book(path: BookPath, query: BookBody):
    """get a book
    get book by id, age or author
    """
    return {"code": 0, "message": "ok", "data": {}}
```

Now you can use `string`, `int`, and `HTTPStatus` as response's key.

```python hl_lines="10 11 12"
from http import HTTPStatus


class BookResponse(BaseModel):
    message: str = Field(..., description="The message")

    
@api.get("/hello/<string:name>",
        responses={
            HTTPStatus.OK: BookResponse, 
            "201": {"content": {"text/csv": {"schema": {"type": "string"}}}},
            204: None
        })
def hello(path: HelloPath):
    message = {"message": f"""Hello {path.name}!"""}

    response = make_response(json.dumps(message), HTTPStatus.OK)
    response.mimetype = "application/json"
    return response
```

![image-20210526104627124](../assets/image-20210526104627124.png)

## Validate responses

By default, responses are not validated. If you need to validate responses, set `validate_response=True`. Here are
several ways to achieve this:

```python
from pydantic import BaseModel

from flask_openapi import APIBlueprint, APIView, OpenAPI


class BookResponse(BaseModel):
    message: str


# 1. APP level
app = OpenAPI(__name__, validate_response=True)

# 2. APIBlueprint level
api = APIBlueprint("book", __name__, validate_response=True)

# 3. APIView level
api_view = APIView()

@api_view.route("/test")
class TestAPI:
    @api_view.doc(responses={201: BookResponse}, validate_response=True)
    def post(self):
        ...

# 4. endpoint level
@app.post("/test", responses={201: BookResponse}, validate_response=True)
def endpoint_test():
    ...
```

You can also customize the default behavior of response validation by using a custom `validate_response_callback`.

```python
from typing import Any, Optional

from flask_openapi import OpenAPI, ResponseDict


def validate_response_callback(response: Any, responses: Optional[ResponseDict] = None) -> Any:
    # Inspect or transform the response before it is returned.
    return response


app = OpenAPI(__name__, validate_response=True, validate_response_callback=validate_response_callback)
```

## More information about OpenAPI responses

- [OpenAPI Responses Object](https://spec.openapis.org/oas/v3.2.0#responses-object), it includes the Response Object.
- [OpenAPI Response Object](https://spec.openapis.org/oas/v3.2.0#response-object).

