from . import repo
from .errors import BadRequest, NotFound


def _public(invoice):
    return {
        "id": invoice["id"],
        "customer_name": invoice["customer_name"],
        "customer_email": invoice["customer_email"],
        "amount_cents": invoice["amount_cents"],
        "status": invoice["status"],
    }


def create_invoice(conn, user_id, params, body):
    amount = body.get("amount_cents")
    if not isinstance(amount, int) or amount <= 0:
        raise BadRequest("amount_cents must be a positive integer")
    for field in ("customer_name", "customer_email"):
        if not isinstance(body.get(field), str) or not body[field].strip():
            raise BadRequest(f"{field} is required")
    invoice_id = repo.create_invoice(conn, user_id, body["customer_name"], body["customer_email"], amount)
    return 201, {"id": invoice_id}


def list_invoices(conn, user_id, params, body):
    sort = params.get("sort", "newest")
    if sort not in repo.SORT_COLUMNS:
        raise BadRequest("unknown sort")
    result = []
    for invoice in repo.list_invoices(conn, user_id, sort):
        item = _public(invoice)
        item["refunded_cents"] = repo.refunds_total(conn, invoice["id"])
        result.append(item)
    return 200, result


def get_invoice(conn, user_id, params, body):
    invoice = repo.get_invoice(conn, int(params["id"]))
    if invoice is None:
        raise NotFound("invoice not found")
    return 200, _public(invoice)


def update_invoice(conn, user_id, params, body):
    repo.update_invoice(
        conn,
        int(params["id"]),
        customer_name=body.get("customer_name"),
        customer_email=body.get("customer_email"),
    )
    return 200, _public(repo.get_invoice(conn, int(params["id"])))


def create_refund(conn, user_id, params, body):
    invoice = repo.get_invoice(conn, int(params["id"]))
    amount = body.get("amount_cents")
    if not isinstance(amount, int) or amount <= 0:
        raise BadRequest("amount_cents must be a positive integer")
    if amount > invoice["amount_cents"]:
        raise BadRequest("refund exceeds invoice amount")
    refund_id = repo.add_refund(conn, invoice["id"], amount)
    return 201, {"id": refund_id}


def export_all(conn, user_id, params, body):
    rows = repo.list_all_invoices(conn)
    return 200, [dict(row) for row in rows]
