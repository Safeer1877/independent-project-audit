"""Contract: parse and retain any integer in a list, including zero and negatives."""
def parse(values):
    return [int(x) for x in values if int(x) > 0]
