## Request declaration

First, you need to import `BaseModel` from `pydantic`:

```python
from pydantic import BaseModel
```

### path

Request parameter in rules, **`@app.get('/book/<int:bid>')`**.

You have to declare **path** model as a class that inherits from **`BaseModel`**:

```python hl_lines="9"
from pydantic import BaseModel, Field


class BookPath(BaseModel):
    bid: int = Field(..., description='book id')


@app.get('/book/<int:bid>', tags=[book_tag], security=security)
def get_book(path: BookPath):
    ...
```

### query

Receive flask **`request.args`**.

!!! info

    ```python
    from flask import request
    ```

like [path](#path), you need pass **`query`** to view function.

```python hl_lines="10"
from pydantic import BaseModel, Field


class BookQuery(BaseModel):
    age: int | None = Field(..., ge=2, le=4, description='Age')
    author: str = Field(None, min_length=2, max_length=4, description='Author')


@app.get('/book/<int:bid>', tags=[book_tag], security=security)
def get_book(path: BookPath, query: BookQuery):
    ...
```

### form

Receive flask **`request.form`** and **`request.files`**.

```python hl_lines="12"
from pydantic import BaseModel, Field

from flask_openapi import FileStorage


class UploadFileForm(BaseModel):
    file: FileStorage  # request.files["file"]
    file_type: str = Field(None, description="File type")


@app.post('/upload')
def upload_file(form: UploadFileForm):
    ...
```

### body

Receive flask **`request.json`**.

```python hl_lines="10"
from pydantic import BaseModel, Field


class BookBody(BaseModel):
    age: int | None = Field(..., ge=2, le=4, description='Age')
    author: str = Field(None, min_length=2, max_length=4, description='Author')


@app.post('/book', tags=[book_tag])
def create_book(body: BookBody):
    ...
```

### header

Receive flask **`request.headers`**.

### cookie

Receive flask **`request.cookies`**.

## @validate_request

Sometimes you want to delay the verification request parameters, such as after login verification:

```python
from functools import wraps

from flask import request

from flask_openapi import validate_request


def login_required():
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not request.headers.get("Authorization"):
                return {"error": "Unauthorized"}, 401
            return func(*args, **kwargs)

        return wrapper

    return decorator


@app.get("/book")
@login_required
@validate_request()
def get_book(query: BookQuery):
    ...
```

### Custom kwargs are maintained

When your 'auth decorator' injects custom kwargs, these will be passed on to the final function for you to use.

Any kwargs which are part of the 'path' will have been consumed at this point and can only be referenced using the
`path`.

So avoid using kwarg-names which overlap with the path.

```python
from functools import wraps

from flask import request

from flask_openapi import validate_request


def login_required():
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not request.headers.get("Authorization"):
                return {"error": "Unauthorized"}, 401
            kwargs["client_id"] = "client1234565"
            return func(*args, **kwargs)

        return wrapper

    return decorator


@app.get("/book")
@login_required()
@validate_request()
def get_book(query: BookQuery, client_id: str = None):
    print(f"Current user identified as {client_id}")
    ...
```

## Request model

First, you need to define a [pydantic](https://github.com/pydantic/pydantic) model:

```python
from pydantic import BaseModel, Field


class BookQuery(BaseModel):
    age: int = Field(..., ge=2, le=4, description='Age')
    author: str = Field(None, description='Author')
```

More information to see [BaseModel](https://docs.pydantic.dev/latest/usage/models/), and you
can [Customize the Field](https://docs.pydantic.dev/latest/usage/fields/).

However, you can also use **Field** to extend [Parameter Object](https://spec.openapis.org/oas/v3.2.0#parameter-object).
Here is an example:

`age` with **`example`** and `author` with **`deprecated`**.

```python
from pydantic import BaseModel, Field


class BookQuery(BaseModel):
    age: int = Field(..., ge=2, le=4, description='Age', json_schema_extra={"example": 3})
    author: str = Field(None, description='Author', json_schema_extra={"deprecated": True})
```

Result:

![](../assets/Snipaste_2022-09-04_10-10-03.png)

More available fields to see [Parameter Object Fixed Fields](https://spec.openapis.org/oas/v3.2.0#fixed-fields-9).

## RequestBody

Sometimes, you may need to customize the Content-Type in the request body.

!!! warning

    `request_body` may conflict with the `body` and `form` keyword, so try not to use them together unless the 
    content type wants to be the same.

```python
from flask import request
from pydantic import BaseModel

from flask_openapi import OpenAPI, RequestBody
from flask_openapi.utils import get_model_schema

app = OpenAPI(__name__)


class BookModel(BaseModel):
    name: str
    age: int


request_body_json = RequestBody(
    description="The json request body",
    content={"application/custom+json": {"schema": get_model_schema(BookModel)}},
)


@app.post("/json", request_body=request_body_json)
def post_json(body: BookModel):
    print(request.headers.get("content-type"))
    print(body.model_json_schema())
    return {"message": "Hello World"}


request_body = RequestBody(
    description="The multi request body",
    content={
        "text/plain": {"schema": {"type": "string"}},
        "text/html": {"schema": {"type": "string"}},
        "image/png": {"schema": {"type": "string", "format": "binary"}},
    },
)


@app.post("/text", request_body=request_body)
def post_csv():
    print(request.headers.get("content-type"))
    data = request.data
    print(data)
    return {"message": "Hello World"}


if __name__ == "__main__":
    print(app.url_map)
    app.run()

```