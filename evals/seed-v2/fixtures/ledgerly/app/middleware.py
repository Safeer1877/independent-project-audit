from . import repo
from .errors import Forbidden, NotFound


def require_owner(conn, user_id, params):
    invoice = repo.get_invoice(conn, int(params["id"]))
    if invoice is None:
        raise NotFound("invoice not found")
    if invoice["owner_id"] != user_id:
        raise Forbidden("not your invoice")
