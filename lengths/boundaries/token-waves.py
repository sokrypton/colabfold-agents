"""Check coverage of the two block orders in WARP call 9. No GPU required."""

from collections import Counter
from heapq import heapreplace


def work(tiles, heads=16):
    """Enumerate the C452 grouping where the five-sample, three-query kernel runs."""
    pairs = (-tiles) % 3
    triples = (tiles - 2 * pairs) // 3
    for head in range(heads):
        start = 0
        for width in [3] * triples + [2] * pairs:
            yield (head, start, width)
            start += width
        assert start == tiles


def trial(tasks, tiles, heads=16, sms=132):
    """Reserve one last pair per head only where it covers the overhang."""
    excess = len(tasks) - sms
    if not (0 < excess <= heads and (-tiles) % 3 > 0):
        return tasks
    last = [item for item in tasks if item[1] == tiles - 2]
    assert len(last) == heads and all(width == 2 for _, _, width in last)
    return [item for item in tasks if item[1] != tiles - 2] + last


def span(tasks, pair_cost, sms=132):
    """Hypothetical queue with a triple cost of 1 and one block per SM."""
    ends = [0.] * sms
    for _, _, width in tasks:
        heapreplace(ends, ends[0] + (pair_cost if width == 2 else 1.))
    return max(ends)


def check():
    for n in range(1409, 1665):
        tiles = (n + 63) // 64
        old = list(work(tiles))
        new = trial(old, tiles)
        assert Counter(old) == Counter(new)
        expected = {(head, tile) for head in range(16) for tile in range(tiles)}
        actual = [(h, i) for h, t, w in new for i in range(t, t + w)]
        assert set(actual) == expected and len(actual) == len(expected)
        assert (new != old) == (1537 <= n <= 1664)
        if tiles in (25, 26):
            # KITE's negative control. Compare the old preload to the new consumer.
            # Each preload covers the same head and first two queries as its block.
            wrong = [i for i, (pre, use) in enumerate(zip(old, new)) if pre[:2] != use[:2]]
            assert wrong == list(range(8, 143))
            assert old[8][:2] == (0, tiles - 2) and new[8][:2] == (1, 0)
        if tiles == 25:
            # Compare against the constant-cost mapping suggested for a quick test.
            mapped = [9 * (i // 8) + i % 8 if i < 128 else 9 * (i - 128) + 8
                      for i in range(144)]
            assert [old[i] for i in mapped] == new
            assert sum(w == 3 for h, t, w in old[132:]) == 8
            assert all(w == 2 for h, t, w in new[132:])
            assert sum(w == 2 for h, t, w in new[:132]) == 20
            assert span(old, .70) == 1.70 and span(new, .70) == 1.40
            assert span(old, 1.) == span(new, 1.) == 2.
        if tiles == 26:
            # ORBIT's negative control. Four early pairs cannot feed all 12 late pairs.
            assert sum(w == 3 for h, t, w in old[132:]) == 10
            assert all(w == 2 for h, t, w in new[132:])
            assert sum(w == 2 for h, t, w in new[:132]) == 4
            assert span(old, .70) == span(new, .70) == 1.70
        if n in (1472, 1536, 1537, 1600, 1601, 1664):
            print(n, 'tokens,', len(old), 'blocks. Triples after slot 132, old and new',
                  *(sum(w == 3 for h, t, w in queue[132:]) for queue in (old, new)))


if __name__ == '__main__':
    check()
