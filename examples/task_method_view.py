"""Run with uv run --no-default-groups --extra swagger examples/task_method_view.py"""

from flask import Blueprint, request
from flask.views import MethodView

from flask_openapi import OpenAPI


class Task(MethodView):
    # Flask's route table describes dispatch. The handler supplies its body and response details.
    openapi = {
        "get": {"responses": {"200": {"description": "Empty task list or requested task ID"}}},
        "post": {
            "requestBody": {"required": True, "content": {"application/json": {"schema": {}}}},
            "responses": {"200": {"description": "Echo of the submitted JSON"}},
        },
        "delete": {"responses": {"204": {"description": "No content"}}},
    }

    def get(self, task_id: str | None = None):
        """List demo tasks or return the task ID supplied in the URL."""
        return {"task_id": task_id} if task_id is not None else []

    def post(self):
        """Echo the submitted JSON in the received field."""
        return {"received": request.get_json()}

    def delete(self, task_id: str):
        """Acknowledge deletion of the given task ID with an empty response."""
        return "", 204


def initialize(app: OpenAPI):
    task_bp = Blueprint("tasks", __name__, url_prefix="/api/tasks")
    task_bp.add_url_rule("", view_func=Task.as_view("tasks"), methods=["GET", "POST"])
    task_bp.add_url_rule("/<string:task_id>", view_func=Task.as_view("task"), methods=["GET", "DELETE"])
    app.register_blueprint(task_bp)


def task_operation_id(*, name: str, path: str, method: str) -> str:
    return f"{name.replace('.', '_')}_{method.lower()}"


app = OpenAPI(__name__, operation_id_callback=task_operation_id)
initialize(app)
app.discover_method_views()

if __name__ == "__main__":
    app.run(port=5051)
