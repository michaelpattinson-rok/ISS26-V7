#!/usr/bin/env python3
"""Bounded streaming scoring oracle; no hardware or provider code."""
from collections import deque
from dataclasses import dataclass, field
import random

MAX64 = 2**64-1

@dataclass
class Capture:
    boot: int
    window: int = 50
    shift: int = 10000
    raw_capacity: int = 2
    score_capacity: int = 4096
    arm_low: int = 3
    tick: int = 0
    armed: bool = False
    lows: int = 0
    previous: int = 0
    segment_start: int = 0
    counts: list = field(default_factory=lambda: [0]*8)
    prompt: list = field(default_factory=lambda: [0]*4)
    delayed: list = field(default_factory=lambda: [0]*4)
    exposure: list = field(default_factory=lambda: [0,0])
    raw: list = field(default_factory=list)
    raw_dropped: int = 0
    upper: deque = field(default_factory=deque)
    lower: deque = field(default_factory=deque)
    # Independent science intervals are [start, end); missing upstream samples
    # and the initial low qualification do not count as valid science exposure.
    intervals: list = field(default_factory=list)
    fault: str = ''

    def feed(self, mask):
        assert 0 <= mask < 256 and self.tick <= MAX64 and not self.fault
        t = self.tick
        if not self.armed:
            self.lows = self.lows + 1 if mask == 0 else 0
            if self.lows >= self.arm_low:
                self.armed = True
                self.previous = 0
                self.segment_start = t + 1
            self.tick += 1
            return
        rise = mask & ~self.previous
        n = rise.bit_count()
        if len(self.upper)+len(self.lower)+n > self.score_capacity:
            self.fault = 'score history full'
            self._end(t)
            raise BufferError(self.fault)
        channels = [i for i in range(8) if rise & (1 << i)]
        if any(self.counts[i] == MAX64 for i in channels):
            self.fault = 'counter overflow'
            self._end(t)
            raise OverflowError(self.fault)
        self.previous = mask
        for i in channels:
            self.counts[i] += 1
            (self.upper if i < 4 else self.lower).append((t, i % 4))
        if rise:
            if len(self.raw) < self.raw_capacity: self.raw.append((t, rise))
            else: self.raw_dropped += 1
        # Every candidate upper time contributes exposure only once its whole
        # comparator window is in this contiguous live interval.
        u = t-self.window
        if u-self.window >= self.segment_start:
            self.exposure[0] += 1
        if u-self.shift-self.window >= self.segment_start:
            self.exposure[1] += 1
        while self.upper and self.upper[0][0] <= u:
            ut, st = self.upper.popleft()
            if ut-self.window >= self.segment_start:
                self.prompt[st] += sum(st == ls and abs(lt-ut) <= self.window for lt,ls in self.lower)
            if ut-self.shift-self.window >= self.segment_start:
                self.delayed[st] += sum(st == ls and abs(lt+self.shift-ut) <= self.window for lt,ls in self.lower)
        # Oldest possible lower needed by the next not-yet-finalized upper.
        cutoff = t-self.shift-2*self.window
        while self.lower and self.lower[0][0] < cutoff:
            self.lower.popleft()
        self.tick += 1

    def _end(self, end):
        if self.armed: self.intervals.append((self.segment_start, end))
        self.armed = False
        self.lows = 0
        self.upper.clear(); self.lower.clear()

    def gap(self, end):
        assert self.tick <= end <= MAX64
        self._end(self.tick)
        self.tick = end
        self.fault = ''

    def checkpoint(self):
        # Snapshot is a cut, not a flush. Pending upper events survive.
        return tuple(self.counts), tuple(self.prompt), tuple(self.delayed), tuple(self.exposure), self.raw_dropped


class BlockRing:
    """Monotonic block tokens; ambiguous IRQs never imply a precise count."""
    def __init__(self, size):
        self.size=size; self.producer=0; self.consumer=0; self.valid=True
    def publish(self, count=1, ambiguous=False):
        if ambiguous:
            self.valid=False; return False
        self.producer += count
        if self.producer-self.consumer > self.size: self.valid=False
        return self.valid
    def consume(self):
        assert self.valid and self.consumer < self.producer
        pos=self.consumer % self.size
        self.consumer += 1
        return pos

def brute(samples, intervals, w, shift):
    counts, prompt, delayed, exposure = [0]*8, [0]*4, [0]*4, [0,0]
    for a,b in intervals:
        ups = [[] for _ in range(4)]; lows = [[] for _ in range(4)]
        prev = 0
        for t in range(a,b):
            rise = samples[t] & ~prev; prev = samples[t]
            for i in range(8):
                if rise & (1 << i):
                    counts[i] += 1
                    (ups if i < 4 else lows)[i%4].append(t)
        for u in range(a,b):
            if u-w >= a and u+w < b: exposure[0] += 1
            if u-shift-w >= a and u+w < b: exposure[1] += 1
        for st in range(4):
            for u in ups[st]:
                if u-w >= a and u+w < b:
                    prompt[st] += sum(abs(l-u)<=w for l in lows[st])
                if u-shift-w >= a and u+w < b:
                    delayed[st] += sum(abs(l+shift-u)<=w for l in lows[st])
    return counts,prompt,delayed,exposure


def tests():
    r=BlockRing(2)
    assert r.publish() and r.consume()==0
    assert r.publish() and r.consume()==1
    assert r.publish() and r.consume()==0
    assert r.publish(2) and not r.publish()
    r=BlockRing(2); assert not r.publish(ambiguous=True)
    rng = random.Random(87131); samples = [0]*15000
    for t in range(len(samples)):
        if rng.random() < .11: samples[t] = rng.randrange(1,256)
    c = Capture(7,shift=30,raw_capacity=1)
    for t,m in enumerate(samples):
        if t in (2000, 7500):
            c.gap(t+3)
        if t < c.tick: continue
        c.feed(m)
        if t % 37 == 0: c.checkpoint()
    c._end(c.tick)
    expected = brute(samples,c.intervals,c.window,c.shift)
    assert (c.counts,c.prompt,c.delayed,c.exposure) == expected
    assert c.raw_dropped > 0 and len(c.raw) == 1
    # High at and after restart cannot become an invented rise.
    x = Capture(8,arm_low=3)
    for m in [255]*10 + [0]*3 + [1]: x.feed(m)
    assert x.counts == [1,0,0,0,0,0,0,0]
    x.gap(x.tick+1)
    for m in [1]*10 + [0]*3 + [1]: x.feed(m)
    assert x.counts[0] == 2
    # A cross-checkpoint pair remains pending.
    x = Capture(9, window=2,shift=10,arm_low=1)
    for m in [0]*4+[1,0]: x.feed(m)
    x.checkpoint()
    for m in [16,0,0,0]: x.feed(m)
    assert x.prompt[0] == 1
    # Primary 1 MHz profile: ±50 us is ±50 ticks and the 10 ms
    # delayed lower edge is 10,000 ticks earlier. Check boundary and
    # periodic snapshots do not clear the pending history.
    z=Capture(boot=55,arm_low=1)
    assert z.window==50 and z.shift==10000
    for tick in range(10260):
        mask = 16 if tick==100 else (1 if tick==10100 else (17 if tick==10200 else 0))
        z.feed(mask)
        if tick in (100,10050,10100,10200): z.checkpoint()
    assert z.prompt[0]==1 and z.delayed[0]==1
    # A counter boundary is a fault rather than wrapping.
    x = Capture(11,arm_low=1); x.feed(0); x.counts[7]=MAX64
    try: x.feed(0x81)
    except OverflowError: assert x.fault and not x.armed and x.counts[0] == 0
    else: raise AssertionError('counter wrap accepted')
    x = Capture(12,tick=MAX64,arm_low=1); x.feed(0)
    try: x.feed(0)
    except AssertionError: pass
    else: raise AssertionError('tick wrap accepted')
    x = Capture(10,score_capacity=1,arm_low=1)
    x.feed(0)
    try: x.feed(255)
    except BufferError: assert not x.armed and x.fault
    else: raise AssertionError('score overflow not reported')
    print('Streaming scorer matched independent brute force over 15,000 ticks, gaps and checkpoints; arming and saturation passed.')

if __name__ == '__main__': tests()
