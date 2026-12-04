"""A small deterministic utility. Contract: stable order, preserve zero, no mutation."""
def dedupe(items):
    return list(dict.fromkeys(items))
