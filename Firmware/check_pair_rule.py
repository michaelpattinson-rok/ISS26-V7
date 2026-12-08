#!/usr/bin/env python3
"""Desktop check of the proposed inclusive pair and shifted exposure rules."""

def pairs(upper, lower, window, shift=0):
    return [(u, l) for u in upper for l in lower if abs((l + shift) - u) <= window]


def exposure(valid, window, shift=0):
    # Integer ticks for which the entire prompt/shifted pair window is live.
    return {u for u in valid if all(u + d - shift in valid for d in range(-window, window + 1))}


def main():
    assert pairs([100], [95, 105, 106], 5) == [(100, 95), (100, 105)]
    assert pairs([100, 101], [100], 5) == [(100, 100), (101, 100)]
    assert pairs([100], [90], 0, 10) == [(100, 90)]
    assert pairs([99, 100], [100, 101], 1) == [(99, 100), (100, 100), (100, 101)]
    live = set(range(0, 30)) - set(range(12, 15))
    assert 11 not in exposure(live, 2)
    assert 17 in exposure(live, 2)
    assert 20 not in exposure(live, 2, 7)
    # Process runs separately: no cross-restart association.
    assert sum(len(pairs(*run, 1)) for run in [([9], []), ([], [10])]) == 0
    print('Pair endpoint, simultaneous, multi-pair, shifted, gap and restart checks passed.')


if __name__ == '__main__':
    main()
