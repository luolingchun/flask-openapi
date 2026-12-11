`flask_openapi` is based on Flask and Pydantic, so you can use it like Flask.

All examples below are self-contained. Copy one into a Python file and run it with `python <file>.py`.

## A Minimal Application

Just like Flask, create `hello.py`:

```python
from flask_openapi import OpenAPI

app = OpenAPI(__name__)


@app.route("/")
def hello_world():
    return "Hello, World!"


if __name__ == "__main__":
    app.run()
```

Then run it:

```shell
python hello.py
```

You should see output similar to:

```text
 * Serving Flask app 'hello'
 * Environment: production
   WARNING: This is a development server. Do not use it in a production deployment.
   Use a production WSGI server instead.
 * Debug mode: off
 * Running on http://127.0.0.1:5000/ (Press CTRL+C to quit)
```

## REST API

You can define `get`, `post`, `put`, `patch`, and `delete` routes with the same style as Flask.

```python
from flask_openapi import OpenAPI

app = OpenAPI(__name__)


@app.get("/book")
def get_books():
    return ["book1", "book2"]


@app.post("/book")
def create_book():
    return {"message": "success"}


if __name__ == "__main__":
    app.run()
```

## APIBlueprint

`APIBlueprint` is based on Flask Blueprint, but you should use `register_api()` instead of `register_blueprint()` so the OpenAPI paths and schemas are merged into the application specification.

```python hl_lines="13"
from flask_openapi import APIBlueprint, OpenAPI

app = OpenAPI(__name__)

api = APIBlueprint("book", __name__, url_prefix="/api")


@api.post("/book")
def create_book():
    return {"message": "success"}


app.register_api(api)

if __name__ == "__main__":
    app.run()
```

## Nested APIBlueprint

An `APIBlueprint` can be registered on another `APIBlueprint`.

For more information, see Flask's documentation on nesting blueprints.

```python hl_lines="20 21"
from flask_openapi import APIBlueprint, OpenAPI

app = OpenAPI(__name__)

api = APIBlueprint("book", __name__, url_prefix="/api/book")
api_english = APIBlueprint("english", __name__)
api_chinese = APIBlueprint("chinese", __name__)


@api_english.post("/english")
def create_english_book():
    return {"message": "english"}


@api_chinese.post("/chinese")
def create_chinese_book():
    return {"message": "chinese"}


api.register_api(api_english)
api.register_api(api_chinese)
app.register_api(api)

if __name__ == "__main__":
    app.run(debug=True)
```

## APIView

`APIView` provides class-based views. Use `route()` on the class and `doc()` on methods.

```python
from pydantic import BaseModel

from flask_openapi import APIView, OpenAPI

app = OpenAPI(__name__)
api_view = APIView(url_prefix="/api/v1")


class BookQuery(BaseModel):
    age: int


class BookBody(BaseModel):
    author: str


@api_view.route("/book")
class BookListAPIView:
    a = 1

    @api_view.doc(summary="get book list")
    def get(self, query: BookQuery):
        print(self.a)
        return query.model_dump_json()

    @api_view.doc(summary="create book")
    def post(self, body: BookBody):
        """Description for a created book."""
        return body.model_dump_json()


app.register_api_view(api_view)

if __name__ == "__main__":
    app.run()
```

You can define a parameter named `view_kwargs` as the only parameter of `__init__`. Pass values through `register_api_view()` and read them from `view_kwargs`.

```python
from flask_openapi import APIView, OpenAPI

app = OpenAPI(__name__)
api_view = APIView()


@api_view.route("/book")
class BookListAPIView:
    def __init__(self, view_kwargs=None):
        view_kwargs = view_kwargs or {}
        self.a = view_kwargs.get("a")

    def get(self):
        return {"a": self.a}


@api_view.route("/book/<id>")
class BookAPIView:
    def __init__(self, view_kwargs=None):
        view_kwargs = view_kwargs or {}
        self.b = view_kwargs.get("b")

    def get(self):
        return {"b": self.b}


app.register_api_view(api_view, view_kwargs={"a": 1, "b": 2})

if __name__ == "__main__":
    app.run()
```

## Async API

Define a view function with `async def`. See Flask's documentation on async and await for runtime details.

!!! info

    You need to install `asgiref` manually:

    ```bash
    pip install flask-openapi[async]

    # or
    pip install asgiref
    ```

```python hl_lines="13"
from pydantic import BaseModel

from flask_openapi import OpenAPI

app = OpenAPI(__name__)


class Query(BaseModel):
    keyword: str


@app.post("/open/api")
async def post_openapi(body: Query):
    print(body)
    return "POST, OpenAPI!"


if __name__ == "__main__":
    app.run()
```
