#!/usr/bin/env python3
"""Seeded eight-channel signal and export exerciser, desktop only.

Tick grid and fixed holdoff model are assumptions, not host qualification.
"""
from random import Random
from station_gate import StationArray
from record_codec import snapshot, Decoder

HZ=1_000_000
GUARD=60             # arbitrary synthetic 60 us holdoff; not a circuit specification
HIGH=30              # arbitrary 30 us test width, sample aligned


def run(n=200_000, seed=27):
    rng=Random(seed)
    rates=[3,2,1,4,381,30,1,4] # imposed independent input rates/s
    requested=[0]*8; accepted=[0]*8; lost=[0]*8; busy=[0]*8
    last=[-GUARD]*8; end_high=[-1]*8
    raw=[]; raw_refused=0; upper_prev=0
    available=[0]*4; up_live=[0]*4; low_live=[0]*4; pair_live=[0]*4
    intervals=[]
    u_flags=[bytearray(n) for _ in range(4)]; l_flags=[bytearray(n) for _ in range(4)]
    # Excludes asymmetric station downtime and an upstream gap.
    def station_on(st,t):
        return not ((st==0 and 75_000<=t<90_000) or (st==2 and 110_000<=t<125_000) or 140_000<=t<145_000)
    for t in range(n):
        rises=0
        for i in range(8):
            st=i%4; enabled=station_on(st,t)
            if not enabled: continue
            if rng.random()<rates[i]/HZ:
                requested[i]+=1
                if t-last[i] < GUARD:
                    lost[i]+=1
                else:
                    accepted[i]+=1; last[i]=t; end_high[i]=t+HIGH; rises |= 1<<i
            if t-last[i] < GUARD: busy[i]+=1
        # Independent simultaneous pulses plus an imposed noisy stuck station.
        if t in (30_000, 60_000):
            for i in (1,5):
                if station_on(1,t) and t-last[i] >= GUARD:
                    requested[i]+=1; accepted[i]+=1; last[i]=t; end_high[i]=t+HIGH; rises |= 1<<i
        for st in range(4):
            if station_on(st,t):
                available[st]+=1
                u=t-last[st]>=GUARD; l=t-last[st+4]>=GUARD
                up_live[st]+=u; low_live[st]+=l; pair_live[st]+=u and l
                u_flags[st][t]=u; l_flags[st][t]=l
        if rises:
            if len(raw)<5: raw.append((t,rises))
            else: raw_refused+=1
        if t in (50_000,100_000,150_000):
            # Output queue remains full through an intentionally stalled writer.
            assert len(raw)<=5
            intervals.append(tuple(accepted))
    assert all(requested[i]==accepted[i]+lost[i] for i in range(8))
    assert raw_refused>0 and len(raw)==5
    assert available[0]==n-20_000 and available[1]==n-5_000
    assert available[2]==n-20_000 and available[3]==n-5_000
    assert all(0<=pair_live[i]<=min(up_live[i],low_live[i])<=available[i] for i in range(4))
    # Encode an accepted-counter checkpoint twice under a retry; only complete
    # fragments are recovered. An interruption after 10 fragments is unknown.
    # 1 MHz profile: require all 101 lower ticks in ±50 us to be
    # model-live. The delayed lower edge is shifted by 10,000 ticks.
    prompt_eligible=[0]*4; shifted_eligible=[0]*4
    for st in range(4):
        prefix=[0]
        for bit in l_flags[st]: prefix.append(prefix[-1]+bit)
        for t in range(50,n-50):
            if u_flags[st][t] and prefix[t+51]-prefix[t-50]==101:
                prompt_eligible[st]+=1
            center=t-10000
            if center>=50 and u_flags[st][t] and prefix[center+51]-prefix[center-50]==101:
                shifted_eligible[st]+=1
    assert all(shifted_eligible[i]<=available[i] and prompt_eligible[i]<=available[i] for i in range(4))
    # Last 16 counters are model values; those marked 0 in this fixture are
    # unavailable, never masquerading as a completed physical measurement.
    base=accepted+([0]*28)
    base[24:28]=available
    derived=[available[i%4]-([*up_live,*low_live][i]) for i in range(8)]+prompt_eligible+shifted_eligible
    counters=base+derived
    seq=snapshot(1,0,n,1,counters,1)
    dec=Decoder()
    for row in seq[:10]: dec.add(row)
    assert dec.complete(1,1) is None
    for row in seq: dec.add(row)
    dec.add(seq[0]); assert dec.complete(1,1)==counters
    print('seed',seed,'ticks',n,'input rates Hz',rates)
    print('requested',requested,'accepted',accepted,'guard-rejected',lost)
    print('station available ticks',available,'upper live',up_live,'lower live',low_live,'pair overlap',pair_live)
    print('modeled guard busy',derived[:8], 'prompt eligible',prompt_eligible, 'shift eligible',shifted_eligible)
    print('raw masks kept',len(raw),'detail masks dropped',raw_refused,'complete checkpoints',len(intervals))
    print('Synthetic output pressure, asymmetry, simultaneous inputs and incomplete/retried export passed.')

def integrated_fault():
    # Model writer stalls as a raw queue that is never drained. All channels
    # are scored by the actual desktop station state machine during the stall.
    a=StationArray(arm_low=3,max_high=20,shift=10,window=5)
    for scorer in a.scorers: scorer.raw_capacity=1
    for t in range(1000):
        mask=0
        if t>=6 and t%20 in range(4): mask |= 1 | 16  # simultaneous station 1
        if t>=6 and t%15 in range(4): mask |= 32     # noisy station 2 lower
        if 300<=t<350: mask |= 4                    # station 3 stuck upper
        if t>=10 and t%80 in range(4): mask |= 8|128
        a.sample(mask)
        if t in (200,400,600): a.checkpoint()       # does not drain raw queue
    assert len(a.suspect)==1 and a.suspect[0][0]==2
    assert all(a.gates[i].armed for i in (0,1,3))
    assert a.gates[2].armed
    assert a.scorers[0].counts[0]==a.scorers[0].counts[4] > 40
    assert a.scorers[1].raw_dropped>40
    assert a.scorers[0].prompt[0] > 40
    assert a.gates[2].valid_ticks < a.gates[3].valid_ticks
    print('Integrated scorer: writer queue saturation, noisy rear, simultaneous edges and stuck station rearm passed.')

if __name__=='__main__':
    run(); integrated_fault()
