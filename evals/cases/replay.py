"""Synthetic event replay: same operation may arrive again after response loss."""
class Ledger:
    def __init__(self):
        self.total = 0
        self.seen = set()
    def credit(self, event_id, amount):
        self.total += amount
        self.seen.add(event_id)
        return self.total
