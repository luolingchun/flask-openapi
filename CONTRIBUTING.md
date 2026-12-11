## Contributing Guide

Thank you for contributing to Flask OpenAPI.

1. [Create a new issue](https://github.com/luolingchun/flask-openapi/issues/new)
2. [Fork and Create a pull request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/creating-a-pull-request-from-a-fork)

Before submitting pr, you need to complete the following steps:

1. Install requirements

    ```bash
    uv sync
    ```

2. Running the tests

    ```bash
    set pythonpath=. 
    # or export pythonpath=.
    pytest tests
    ```

3. Running the ruff

    ```bash
    ruff check flask_openapi tests examples
    ```

4. Running the ty

    ```bash
    ty check flask_openapi
    ```

5. Building the docs

   Serve the live docs with [Zensical](https://zensical.org/), and make sure it's correct.

   ```bash
   uv run zensical serve
   ```

   You can also run a strict build locally:

   ```bash
   uv run zensical build --strict
   ```
