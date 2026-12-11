# Core Concepts

This page defines the main building blocks of `flask-openapi`. Read it before customizing request parsing, response validation, or documentation generation.

## Building blocks

| Concept | Implementation | Responsibility |
|---|---|---|
| OpenAPI application | `OpenAPI` | A `Flask` subclass that owns routes, the OpenAPI document, documentation UI, and the CLI command. |
| API blueprint | `APIBlueprint` | A `Blueprint` subclass that defines function-based routes and collects their OpenAPI metadata. |
| API view | `APIView` | A class-based route container that maps HTTP methods to class methods. |
| Endpoint | Flask view function | The function Flask calls for a request. `create_view_func()` wraps the user function. |
| Operation | OpenAPI `Operation` | The documented form of one endpoint: summary, parameters, responses, security, tags, and extensions. |
| Schema | Pydantic JSON Schema | The generated structure used for request and response models in the OpenAPI document. |
| Plugin | entry point in `flask_openapi.plugins` | Adds a documentation UI without coupling the core library to a specific UI package. |

## Request lifecycle

1. Flask matches the URL rule and calls the generated view function.
2. `create_view_func()` checks whether the user function is synchronous or asynchronous.
3. `_validate_request()` parses the reserved parameter names and validates them with Pydantic.
4. The user function receives validated model instances.
5. If response validation is enabled and `responses` are declared, `validate_response_callback` checks the return value.
6. Flask converts the return value into a response.

See [Parameter Contract](Usage/Parameter_Contract.md) for reserved parameter names and validation details.

## Documentation lifecycle

1. Route decorators collect metadata into `paths`, `tags`, and `components_schemas`.
2. `APIBlueprint.register_api()` merges nested blueprint metadata.
3. `OpenAPI.register_api()` / `OpenAPI.register_api_view()` merges metadata into the application.
4. `OpenAPI.generate_spec_json()` builds the OpenAPI 3.2.0 document.
5. The document is served at `/openapi/openapi.json` by default, and documentation UIs read from it.

## Scope hierarchy

Configuration can be set at several levels:

```text
endpoint / view method
    > APIBlueprint / APIView
        > OpenAPI application
```

Not every option uses the same merge strategy. See [Configuration Precedence](Usage/Configuration_Precedence.md) for the exact rules.

## Source of truth

- Runtime behavior is defined by the source code and tests.
- Public API surface is defined by `flask_openapi/__init__.py`.
- Documentation describes supported public behavior.
- If documentation and tests disagree, tests reflect the current implementation.

## See also

- [Quickstart](Quickstart.md)
- [Parameter Contract](Usage/Parameter_Contract.md)
- [Configuration Precedence](Usage/Configuration_Precedence.md)
- [Troubleshooting](Troubleshooting.md)
