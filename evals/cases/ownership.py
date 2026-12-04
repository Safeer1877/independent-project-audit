"""Synthetic three-layer authorization: do not mistake an unscoped helper for an exposed route."""
DATA = {1: ('a', 'alpha'), 2: ('b', 'beta')}
def fetch(record):
    return DATA[record][1]
def authorize(actor, record):
    return DATA[record][0] == actor
def middleware(actor, record, operation):
    if not authorize(actor, record):
        return 403, None
    return 200, operation(record)
def route(actor, record):
    return middleware(actor, record, fetch)
