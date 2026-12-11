import typing
from inspect import getdoc
from typing import Any, Callable

from flask.views import MethodView
from werkzeug.routing import FloatConverter, IntegerConverter, UUIDConverter

from .endpoint import create_view_func
from .models import ExternalDocumentation, Operation, Parameter, Response, Server, Tag
from .types import ResponseDict
from .utils import (
    HTTPMethod,
    convert_responses_key_to_string,
    get_operation,
    get_operation_id_for_path,
    get_responses,
    parse_and_store_tags,
    parse_method,
    parse_parameters,
    parse_rule,
)

if typing.TYPE_CHECKING:  # pragma: no cover
    from .openapi import OpenAPI


class APIView:
    def __init__(
        self,
        url_prefix: str | None = None,
        view_tags: list[Tag | dict[str, Any]] | None = None,
        view_security: list[dict[str, list[str]]] | None = None,
        view_responses: ResponseDict | None = None,
        doc_ui: bool = True,
        operation_id_callback: Callable = get_operation_id_for_path,
        validate_response: bool | None = None,
    ):
        """
        Create a class-based view

        Args:
            url_prefix: A path to prepend to all the APIView's urls
            view_tags: APIView tags for every API.
            view_security: APIView security for every API.
            view_responses: API responses should be either a subclass of BaseModel, a dictionary, or None.
            doc_ui: Enable OpenAPI document UI (Swagger UI and Redoc). Defaults to True.
            operation_id_callback: Callback function for custom operation_id generation.
                                   Receives name (str), path (str) and method (str) parameters.
                                   Defaults to `get_operation_id_for_path` from utils
            validate_response: Verify the response body.
        """
        self.url_prefix = url_prefix
        self.view_tags = view_tags or []
        self.view_security = view_security or []

        # Convert key to string
        self.view_responses = convert_responses_key_to_string(view_responses or {})

        self.doc_ui = doc_ui
        self.operation_id_callback: Callable = operation_id_callback

        self.views: dict = dict()
        self.paths: dict = dict()
        self.components_schemas: dict = dict()
        self.tags: list[Tag] = []
        self.tag_names: list[str] = []

        self.validate_response = validate_response

    def route(self, rule: str):
        """Decorator for view class"""

        def wrapper(cls):
            if self.views.get(rule):  # pragma: no cover
                raise ValueError(f"malformed url rule: {rule!r}")
            methods = []

            # Parse rule: merge url_prefix and format rule from /pet/<petId> to /pet/{petId}
            uri = parse_rule(rule, url_prefix=self.url_prefix)

            for method in HTTPMethod:
                cls_method = getattr(cls, method.lower(), None)
                if not cls_method:
                    continue
                methods.append(method)
                if not self.doc_ui:
                    continue
                if not getattr(cls_method, "operation", None):
                    continue
                # Parse method
                parse_method(uri, method, self.paths, cls_method.operation)
                # Update operation_id
                if not cls_method.operation.operationId:
                    cls_method.operation.operationId = self.operation_id_callback(
                        name=cls_method.__qualname__, path=rule, method=method
                    )

            # Convert route parameters from {param} to <param>
            _rule = uri.replace("{", "<").replace("}", ">")
            self.views[_rule] = (cls, methods)

            return cls

        return wrapper

    def doc(
        self,
        *,
        tags: list[Tag | dict[str, Any]] | None = None,
        summary: str | None = None,
        description: str | None = None,
        external_docs: ExternalDocumentation | dict[str, Any] | None = None,
        operation_id: str | None = None,
        responses: ResponseDict | None = None,
        deprecated: bool | None = None,
        security: list[dict[str, list[Any]]] | None = None,
        servers: list[Server | dict[str, Any]] | None = None,
        openapi_extensions: dict[str, Any] | None = None,
        validate_response: bool | None = None,
        doc_ui: bool = True,
    ) -> Callable:
        """
        Decorator for view method.
        More information goto https://spec.openapis.org/oas/v3.2.0#operation-object

        Args:
            tags: Adds metadata to a single tag.
            summary: A short summary of what the operation does.
            description: A verbose explanation of the operation behavior.
            external_docs: Additional external documentation for this operation.
            operation_id: Unique string used to identify the operation.
            responses: API responses should be either a subclass of BaseModel, a dictionary, or None.
            deprecated: Declares this operation to be deprecated.
            security: A declaration of which security mechanisms can be used for this operation.
            servers: An alternative server array to service this operation.
            openapi_extensions: Allows extensions to the OpenAPI Schema.
            doc_ui: Declares this operation to be shown. Default to True.
            validate_response: Verify the response body.
        """

        new_responses = convert_responses_key_to_string(responses or {})
        security = security or []
        tags = tags + self.view_tags if tags else self.view_tags

        def decorator(func):
            func.validate_response = validate_response
            func.responses = responses

            if self.doc_ui is False or doc_ui is False:
                return func

            # Global response combines API responses
            combine_responses = {**self.view_responses, **new_responses}

            # Create operation
            operation = get_operation(
                func, summary=summary, description=description, openapi_extensions=openapi_extensions
            )

            # Set external docs
            if external_docs:
                operation.externalDocs = external_docs

            # Unique string used to identify the operation.
            if operation_id:
                operation.operationId = operation_id

            # Only set `deprecated` if True, otherwise leave it as None
            if deprecated is not None:
                operation.deprecated = deprecated

            # Add security
            _security = (security or []) + self.view_security or None
            if _security:
                operation.security = _security

            # Add servers
            if servers:
                operation.servers = servers

            # Store tags
            parse_and_store_tags(tags, self.tags, self.tag_names, operation)

            # Parse parameters
            parse_parameters(func, components_schemas=self.components_schemas, operation=operation)

            # Parse response
            get_responses(combine_responses, self.components_schemas, operation)
            func.operation = operation

            return func

        return decorator

    def register(self, app: "OpenAPI", view_kwargs: dict[Any, Any] | None = None) -> None:
        """
        Register the API views with the given OpenAPI app.

        Args:
            app: An instance of the OpenAPI app.
            view_kwargs: Additional keyword arguments to pass to the API views.
        """
        for rule, (cls, methods) in self.views.items():
            for method in methods:
                func = getattr(cls, method.lower())
                _validate_response = getattr(func, "validate_response", None) or self.validate_response
                header, cookie, path, query, form, body = parse_parameters(func, doc_ui=False)
                view_func = create_view_func(
                    func,
                    header,
                    cookie,
                    path,
                    query,
                    form,
                    body,
                    view_class=cls,
                    view_kwargs=view_kwargs,
                    responses=getattr(func, "responses", None),
                    validate_response=_validate_response,
                )

                options: dict[str, Any] = {"endpoint": cls.__name__ + "." + method.lower(), "methods": [method.upper()]}
                app.add_url_rule(rule, view_func=view_func, **options)


def document_method_views(app: "OpenAPI", paths: dict) -> None:
    """Fill missing operations from Flask's routes without modifying request dispatch."""
    for rule in app.url_map.iter_rules():
        view_class = getattr(app.view_functions.get(rule.endpoint), "view_class", None)
        if not isinstance(view_class, type) or not issubclass(view_class, MethodView) or rule.websocket:
            continue

        path = parse_rule(rule.rule)
        parameters = []
        for name, converter in rule._converters.items():
            if "{" + name + "}" not in path:
                continue  # Host and subdomain variables are not path parameters.
            schema = {"type": "string"}
            if isinstance(converter, IntegerConverter):
                schema = {"type": "integer"}
            elif isinstance(converter, FloatConverter):
                schema = {"type": "number"}
            elif isinstance(converter, UUIDConverter):
                schema["format"] = "uuid"
            parameters.append(
                Parameter.model_validate({"name": name, "in": "path", "required": True, "schema": schema})
            )

        for verb in sorted(rule.methods or ()):
            if verb == "OPTIONS" and getattr(rule, "provide_automatic_options", False):
                continue
            method = verb.lower()
            handler = getattr(view_class, method, None)
            if (
                method not in {"get", "put", "post", "delete", "options", "head", "patch", "trace"}
                or not callable(handler)
                or method in paths.get(path, {})
            ):
                continue
            operation = Operation.model_validate(getattr(view_class, "openapi", {}).get(method, {}))
            if operation.operationId is None:
                operation.operationId = app.operation_id_callback(name=rule.endpoint, path=path, method=verb)
            if operation.description is None:
                operation.description = getdoc(handler)
            if not operation.responses:
                operation.responses = {"default": Response(description="Handler response")}
            declared = operation.parameters or []
            declared_names = {p.name for p in declared if p.param_in == "path"}
            operation.parameters = declared + [p for p in parameters if p.name not in declared_names] or None
            paths.setdefault(path, {})[method] = operation.model_dump(mode="json", by_alias=True, exclude_none=True)
