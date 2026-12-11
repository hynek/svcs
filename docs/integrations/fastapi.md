# FastAPI

*svcs*'s *centralization* and *on-demand* capabilities are a great complement to FastAPI's dependency injection system – especially when the annotated decorator approach becomes unwieldy because of too many dependencies.

*svcs*'s [FastAPI](https://fastapi.tiangolo.com) integration stores the {class}`svcs.Registry` on the *lifespan state* and the {class}`svcs.Container` is a [dependency](https://fastapi.tiangolo.com/tutorial/dependencies/) that can be injected into your views.
That makes very little API necessary from *svcs* itself.

(fastapi-init)=

## Initialization

FastAPI inherited the [`request.state`](https://www.starlette.io/requests/#other-state) attribute from [*starlette*](https://www.starlette.io/) and *svcs* uses it to store the {class}`svcs.Registry` on it.

To get it there you have to instantiate your FastAPI application with a *lifespan*.
Whatever this lifespan yields, becomes the initial request state via shallow copy.

To keep track of its registry for later overwriting, *svcs* comes with the {class}`svcs.fastapi.lifespan` decorator that remembers the registry on the lifespan object:

```python
from fastapi import FastAPI

import svcs


@svcs.fastapi.lifespan
async def lifespan(app: FastAPI, registry: svcs.Registry):
    registry.register_factory(Database, Database.connect)

    yield {"your": "other", "initial": "state"}

    # Registry is closed automatically when the app is done.


app = FastAPI(lifespan=lifespan)
```

::: {tip}
In larger applications, the {class}`svcs.fastapi.lifespan` wrapper also works as a `lifespan` function for [`fastapi.APIRouter`](https://fastapi.tiangolo.com/reference/apirouter/).
Your wrapped lifespan function still receives the same parameters:
the [`fastapi.FastAPI`](https://fastapi.tiangolo.com/reference/fastapi/) instance the router is included in, and a {class}`svcs.Registry`.

However, FastAPI merges the application lifespan state with all its routers' lifespan states into one mapping that becomes `request.state`.
Therefore, you **can't** have per-router scoped registries.
{func}`svcs.fastapi.get_registry` follows the same precedence and returns the same registry that the requests receive.
:::

::: {seealso}
- [Lifespan state](https://www.starlette.io/lifespan/) in *starlette* documentation.
- [Lifespan](https://fastapi.tiangolo.com/advanced/events/) in FastAPI documentation (more verbose, but doesn't mention lifespan state).
:::

(fastapi-get)=

## Service acquisition

*svcs* comes with the {func}`svcs.fastapi.container` dependency that will inject a request-scoped {class}`svcs.Container` into your views if the application is correctly initialized:

```python
from typing import Annotated

from fastapi import Depends


@app.get("/")
async def index(
    services: Annotated[svcs.Container, Depends(svcs.fastapi.container)],
):
    db = services.get(Database)
```

For your convenience, *svcs* comes with the alias {class}`svcs.fastapi.DepContainer` that allows you to use the shorter and even nicer:

```python
@app.get("/")
async def index(services: svcs.fastapi.DepContainer):
    db = services.get(Database)
```

If **all** services in a container have synchronous cleanup, you can use {class}`svcs.fastapi.DepSyncContainer`, the alias for {func}`svcs.fastapi.sync_container`.
FastAPI then runs cleanup in its thread pool, so the cleanup doesn't block your event loop.
The view and the cleanup can run on different worker threads.

```python
@app.get("/")
def index(services: svcs.fastapi.DepSyncContainer):
    db = services.get(Database)
```

Use the same dependency in a view and its dependencies to share one container.
If a request uses both `DepSyncContainer` and `DepContainer`, each provider creates its own container.

For the rarer case that a view needs the registry itself instead of a container, *svcs* also comes with the {func}`svcs.fastapi.registry` dependency and its alias {class}`svcs.fastapi.DepRegistry`:

```python
@app.get("/")
async def index(registry: svcs.fastapi.DepRegistry): ...
```

(fastapi-health)=

## Health checks

With the help of the {func}`svcs.fastapi.container` dependency you can easily add a health check endpoint to your application without any special API:

```{literalinclude} ../examples/fastapi/health_check.py
```


## Testing

The centralized service registry makes it straight-forward to selectively replace dependencies within your application in tests even if you have many dependencies to handle.

Let's take this simple FastAPI application as an example:

```{literalinclude} ../examples/fastapi/simple_fastapi_app.py
```

Now if you want to make a request against the `get_user` view, but want the database to raise an error to see if it's properly handled, you can do this:

```{literalinclude} ../examples/fastapi/test_simple_fastapi_app.py
```

As you can see, {func}`svcs.fastapi.get_registry` returns the running application's registry, so you can overwrite services on it.
It also accepts a {class}`fastapi.testclient.TestClient`, so your tests don't need access to the application object itself.
The registry is also accessible as `lifespan.registry` on the decorated lifespan object.

::: {important}
You must overwrite *after* the application has been initialized.
Otherwise the lifespan function overwrites your settings.
:::


## Cleanup

Both container dependencies clean up services at the end of the request.
Use {class}`svcs.fastapi.DepContainer` for services that need async cleanup.


## API reference

### Application life cycle

```{eval-rst}
.. autoclass:: svcs.fastapi.lifespan(lifespan)

.. autofunction:: svcs.fastapi.get_registry

.. seealso:: :ref:`fastapi-init`
```


### Service acquisition

```{eval-rst}
.. autofunction:: svcs.fastapi.container

.. autoclass:: svcs.fastapi.DepContainer

.. autofunction:: svcs.fastapi.sync_container

.. autoclass:: svcs.fastapi.DepSyncContainer

.. autofunction:: svcs.fastapi.registry

.. autoclass:: svcs.fastapi.DepRegistry

.. seealso:: :ref:`fastapi-get`
```
