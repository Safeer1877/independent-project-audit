import re

from . import handlers
from .auth import Unauthorized, authenticate
from .errors import HttpError, NotFound
from .middleware import require_owner

# (method, path pattern, handler, middlewares)
ROUTES = [
    ("POST", r"^/invoices$", handlers.create_invoice, []),
    ("GET", r"^/invoices$", handlers.list_invoices, []),
    ("GET", r"^/invoices/(?P<id>\d+)$", handlers.get_invoice, []),
    ("PUT", r"^/invoices/(?P<id>\d+)$", handlers.update_invoice, [require_owner]),
    ("POST", r"^/invoices/(?P<id>\d+)/refunds$", handlers.create_refund, [require_owner]),
]


def dispatch(conn, method, path, query, token, body):
    for route_method, pattern, handler, middlewares in ROUTES:
        match = re.match(pattern, path)
        if route_method != method or not match:
            continue
        try:
            user_id = authenticate(conn, token)
            params = {**query, **match.groupdict()}
            for middleware in middlewares:
                middleware(conn, user_id, params)
            return handler(conn, user_id, params, body or {})
        except Unauthorized as exc:
            return 401, {"error": str(exc)}
        except HttpError as exc:
            return exc.status, {"error": exc.message}
    return 404, {"error": "no route"}
