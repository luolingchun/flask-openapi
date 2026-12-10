from flask import Blueprint, request
from flask.views import MethodView

from flask_openapi import OpenAPI


class Task(MethodView):
    openapi = {"delete": {"responses": {"204": {"description": "Deleted"}}}}

    def get(self, task_id=None):
        """Read tasks."""
        return {"task_id": task_id}

    def post(self):
        return request.get_json()

    def delete(self, task_id=None):
        return "", 204


def test_blueprint_method_view_discovery():
    app = OpenAPI(__name__)
    tasks = Blueprint("tasks", __name__)
    tasks.add_url_rule("", view_func=Task.as_view("tasks"))
    tasks.add_url_rule("/<int:task_id>", view_func=Task.as_view("task"), methods=["GET", "DELETE"])
    app.register_blueprint(tasks, url_prefix="/tasks")
    assert app.api_doc["paths"] == {}

    app.discover_method_views()
    client = app.test_client()
    paths = client.get("/openapi/openapi.json").json["paths"]
    assert set(paths) == {"/tasks", "/tasks/{task_id}"}
    assert set(paths["/tasks"]) == {"get", "post", "delete"}
    detail = paths["/tasks/{task_id}"]
    assert set(detail) == {"get", "delete"}
    assert detail["get"]["description"] == "Read tasks."
    assert detail["get"]["parameters"] == [
        {"name": "task_id", "in": "path", "required": True, "schema": {"type": "integer"}}
    ]
    assert detail["delete"]["responses"] == {"204": {"description": "Deleted"}}
    assert len({op["operationId"] for item in paths.values() for op in item.values()}) == 5
    assert client.get("/tasks/23").json == {"task_id": 23}
    assert client.post("/tasks", json={"id": 1}).json == {"id": 1}
    assert client.post("/tasks/23").status_code == 405

    app.discover_method_views()
    assert app.api_doc["paths"] == paths


def test_discovery_preserves_explicit_operations_and_uses_callback():
    app = OpenAPI(__name__, operation_id_callback=lambda *, name, path, method: f"{name}:{method}:{path}")
    app.discover_method_views()

    @app.get("/tasks", operation_id="listTasks", summary="Explicit documentation")
    def list_tasks():
        return []

    app.add_url_rule("/tasks", view_func=Task.as_view("tasks"), methods=["GET", "POST"])
    ops = app.api_doc["paths"]["/tasks"]
    assert ops["get"]["operationId"] == "listTasks"
    assert ops["get"]["summary"] == "Explicit documentation"
    assert ops["post"]["operationId"] == "tasks:POST:/tasks"
    assert ops["post"]["responses"] == {"default": {"description": "Handler response"}}
