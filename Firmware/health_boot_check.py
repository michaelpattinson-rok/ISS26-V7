#!/usr/bin/env python3
"""Desktop model of masked acknowledgment and exposed-input qualification."""
from dataclasses import dataclass, field

@dataclass
class Health:
    settle_required: int = 1_000_000  # provisional 1 s at 1 MHz
    quiet_required: int = 2_000       # provisional 2 ms at 1 MHz
    raw_ok: bool = False
    gp12_high: bool = True
    latched_fault: bool = True
    fault_recorded: bool = False
    settled: bool = False
    quiet: list = field(default_factory=lambda: [0]*4)
    station_valid: list = field(default_factory=lambda: [False]*4)
    previous: int = 0
    last_good: int = 0
    unknown: tuple | None = None
    counts: list = field(default_factory=lambda: [0]*8)

    @property
    def ready(self): return self.raw_ok and not self.latched_fault

    def rail(self,good):
        self.raw_ok=good
        if not good:
            # The modeled retained hardware fault blocks science immediately.
            self.latched_fault=True
            self.station_valid=[False]*4; self.quiet=[0]*4
            self.settled=False; self.fault_recorded=False

    def observe_fault(self,t):
        assert self.latched_fault
        self.gp12_high=True; self.station_valid=[False]*4
        self.quiet=[0]*4; self.settled=False
        self.unknown=(self.last_good,t); self.fault_recorded=True

    def acknowledge(self):
        assert self.fault_recorded and self.gp12_high and self.latched_fault
        # The active fault keeps the buffer masked during this acknowledgment.
        self.gp12_high=False
        assert not self.ready
        self.gp12_high=True
        if self.raw_ok: self.latched_fault=False
        self.settled=False

    def settle(self,healthy_ticks):
        # This is a test abstraction. An unretained transient invalidates it.
        assert self.gp12_high and self.ready
        assert healthy_ticks>=self.settle_required
        self.settled=True

    def enable(self):
        assert self.gp12_high and self.ready and self.settled
        self.gp12_high=False
        self.quiet=[0]*4; self.station_valid=[False]*4
        self.previous=0

    def sample(self,mask):
        assert 0<=mask<256
        # Masked samples contain no evidence of the real inputs.
        if self.gp12_high or not self.ready:
            return
        for station in range(4):
            bits=(1<<station)|(1<<(station+4))
            if not self.station_valid[station]:
                if mask & bits:
                    self.quiet[station]=0
                else:
                    self.quiet[station]+=1
                    if self.quiet[station]>=self.quiet_required:
                        # This sample qualifies low. Science starts on the next.
                        self.station_valid[station]=True
            else:
                rise=mask & ~self.previous & bits
                for channel in (station,station+4):
                    if rise & (1<<channel): self.counts[channel]+=1
        self.previous=mask


def start(h):
    h.observe_fault(0)
    h.acknowledge(); assert h.latched_fault
    h.rail(True); h.acknowledge(); assert h.ready


def tests():
    h=Health(settle_required=10,quiet_required=3)
    start(h)
    # Low-looking masked inputs cannot count toward settling or quiet time.
    for _ in range(20): h.sample(0)
    assert h.quiet==[0]*4 and not any(h.station_valid)
    h.settle(10)
    for _ in range(20): h.sample(0)
    assert h.quiet==[0]*4 and not any(h.station_valid)
    h.enable(); assert not h.gp12_high and not any(h.station_valid)
    # U1 is physically stuck high on enable. Only other stations qualify.
    for _ in range(4): h.sample(1)
    assert h.station_valid==[False,True,True,True]
    assert h.counts==[0]*8
    # Three real post-enable low samples qualify station 1. No artificial edge.
    for _ in range(3): h.sample(0)
    assert all(h.station_valid) and h.counts==[0]*8
    # Simultaneous edges after qualification count exactly once per channel.
    h.sample(0xff); h.sample(0xff)
    assert h.counts==[1]*8
    h.last_good=100
    # Fault during a writer stall remains latched after raw recovery.
    h.rail(False); h.rail(True); assert not h.ready and not any(h.station_valid) and not h.gp12_high
    h.observe_fault(150); assert h.unknown==(100,150)
    h.acknowledge(); assert h.ready
    # A second dropout during settling revokes settling and requires a new log.
    h.rail(False); h.rail(True)
    assert not h.ready and not h.settled and not h.fault_recorded
    try: h.settle(10)
    except AssertionError: pass
    else: raise AssertionError('dropout during settling accepted')
    h.observe_fault(160); h.acknowledge(); h.settle(10); h.enable()
    assert not any(h.station_valid)
    for _ in range(3): h.sample(0)
    assert all(h.station_valid) and h.counts==[1]*8
    print('Health gate: masked quiet rejected, exposed stuck high, independent rearm, simultaneous edges, writer stall and settling dropout passed.')

if __name__=='__main__': tests()
