#!/usr/bin/env python3
"""Independent per-station arming and stuck-high validity model."""
from dataclasses import dataclass, field
from pulse_width import PulseWidths

@dataclass
class Gate:
    arm_low: int = 3
    max_high: int = 100
    armed: bool = False
    low_ticks: int = 0
    high_ticks: list = field(default_factory=lambda: [0,0])
    high_start: list = field(default_factory=lambda: [0,0])
    # Intervals marked suspect must be excluded from scientific analysis.
    suspect: tuple | None = None
    previous: int = 0
    valid_ticks: int = 0
    stuck_count: int = 0

    def sample(self,t,mask):
        assert 0 <= mask < 4
        if not self.armed:
            self.low_ticks = self.low_ticks+1 if mask == 0 else 0
            if self.low_ticks >= self.arm_low:
                self.armed=True; self.previous=0; self.high_ticks=[0,0]
            return 0
        for bit in range(2):
            if mask & (1 << bit):
                if self.high_ticks[bit] == 0: self.high_start[bit]=t
                self.high_ticks[bit] += 1
            else:
                self.high_ticks[bit]=0
        stuck=[i for i in range(2) if self.high_ticks[i] > self.max_high]
        if stuck:
            self.suspect=(min(self.high_start[i] for i in stuck),t+1)
            self.stuck_count+=1; self.armed=False; self.low_ticks=0
            self.previous=0
            return 0
        rising=mask & ~self.previous
        self.previous=mask
        self.valid_ticks+=1
        return rising

    def gap(self):
        self.armed=False; self.low_ticks=0; self.high_ticks=[0,0]; self.previous=0


def tests():
    gates=[Gate(max_high=3),Gate(max_high=3)]
    for t in range(3):
        for gate in gates: gate.sample(t,0)
    assert gates[0].sample(3,1)==1 and gates[1].sample(3,1)==1
    for t in range(4,7):
        gates[0].sample(t,1); gates[1].sample(t,0)
    assert not gates[0].armed and gates[0].suspect==(3,7)
    assert gates[1].armed and gates[1].valid_ticks==4
    for t in range(7,11): assert gates[0].sample(t,1)==0
    for t in range(11,14): assert gates[0].sample(t,0)==0
    assert gates[0].armed and gates[0].sample(14,1)==1
    gates[0].gap()
    assert gates[0].sample(15,1)==0 and not gates[0].armed
    print('Station gate: independent exposure, stuck-high hazard, low rearm and restart checks passed.')

if __name__=='__main__': tests()

class StationArray:
    """Four independent gate and pair scorers, sharing one sampled clock.

    A stuck interval invalidates any overlapping published checkpoint interval,
    because already published counters cannot be rolled back from RAM history.
    """
    def __init__(self, arm_low=3, max_high=100, shift=10000, window=50, widths=False):
        from capture_model import Capture
        self.gates=[Gate(arm_low=arm_low,max_high=max_high) for _ in range(4)]
        self.scorers=[Capture(boot=i,shift=shift,window=window,arm_low=1) for i in range(4)]
        self.tick=0
        self.suspect=[]
        self.widths=PulseWidths() if widths else None
    def sample(self,mask):
        for st,(gate,score) in enumerate(zip(self.gates,self.scorers)):
            bits=((mask>>st)&1) | (((mask>>(st+4))&1)<<1)
            was=gate.armed
            previous=gate.previous
            rising=gate.sample(self.tick,bits)
            if was and not gate.armed:
                score._end(self.tick)
                self.suspect.append((st,*gate.suspect))
                if self.widths is not None:
                    self.widths.censor_station(st)
            elif not was and gate.armed:
                score.tick=self.tick+1; score.armed=True
                score.segment_start=self.tick+1; score.previous=0
            elif gate.armed:
                assert score.tick==self.tick
                score.feed((bits&1)|((bits&2)<<3))
                if self.widths is not None and previous!=bits:
                    self.widths.transition(st,self.tick,rising,previous & ~bits)
        self.tick+=1
    def checkpoint(self):
        return [(s.checkpoint(),g.valid_ticks) for s,g in zip(self.scorers,self.gates)]
    def gap(self, end):
        assert end >= self.tick
        for st,(gate,score) in enumerate(zip(self.gates,self.scorers)):
            gate.gap()
            score._end(self.tick)
            score.tick=end
            score.fault=''  # The gap terminates any overflowed pair history.
            if self.widths is not None:
                self.widths.censor_station(st)
        self.tick=end

    def change_width_generation(self,generation):
        """Seal the previous histogram before the next mask in a new configuration."""
        previous=self.widths
        if previous is None or generation<=previous.generation:
            raise ValueError('Expected an enabled observer and a newer width configuration')
        new=PulseWidths(generation)
        for st in range(4):
            previous.censor_station(st)
        self.widths=new
        return previous


def array_tests():
    a=StationArray(arm_low=2,max_high=3,shift=10,window=5)
    for _ in range(2): a.sample(0)
    a.sample(1)
    for _ in range(3): a.sample(1)
    assert not a.gates[0].armed and all(g.armed for g in a.gates[1:])
    assert a.suspect == [(0,2,6)]
    assert a.checkpoint()[1][1] > a.checkpoint()[0][1]
    for _ in range(2): a.sample(0)
    assert a.gates[0].armed
    a.sample(1); assert a.scorers[0].counts[0] == 2
    a.gap(a.tick+10)
    a.sample(1); assert a.scorers[0].counts[0] == 2
    print('Four-station independent gating, suspect interval and checkpoint state passed.')
