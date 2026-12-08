"""Replay primary counts and optional pulse widths on the same 1 MHz sampled masks."""
import argparse
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter
import json
import math
from statistics import median
from time import perf_counter_ns

from capture_model import BlockRing
from pulse_width import PulseWidths, CENSORED, FIELDS, UPPER_TICKS, decode_snapshot, logging_budget
from record_codec import Decoder, snapshot
from station_gate import StationArray


def add_high(data, bit, start, stop):
    for t in range(math.ceil(start),math.ceil(stop)):
        data[t] |= 1 << bit


def source():
    a=bytearray(25100)
    # Delayed pair at 12,400, plus prompt endpoints included and just excluded.
    for bit,start,width in [(4,2400,2),(0,12400,2),(1,13400,2),(5,13450,2),(6,13651,2),(2,13600,2)]:
        add_high(a,bit,start,start+width)
    for ch in range(8):
        add_high(a,ch,3100.15,3100.15+(1.295 if ch<4 else 1.545))
    # A short unsampled low merges two physical pulses. A longer low resolves them.
    for start,stop in [(3200.2,3204.1),(3204.4,3208.1),(3300.1,3304.1),(3306.2,3310.2)]:
        add_high(a,1,start,stop)
    for ch in (3,7):
        add_high(a,ch,4094.6,4097.4)
    for phase in range(64):
        start=6500+40*phase+(phase+.5)/64
        for ch,width in ((0,.5),(1,1.295),(2,10.21),(4,.63),(5,1.545),(6,12.265)):
            add_high(a,ch,start,start+width)
    # Pending at the gate and DMA gaps. Falling in missing data cannot close either pulse.
    add_high(a,7,15096,15119)
    add_high(a,6,18046,18112)
    # High lasts beyond the existing station timeout. Another station remains active.
    add_high(a,0,21100,21240)
    add_high(a,4,21196,21209)
    for t in (21201,21204,21207):
        add_high(a,1,t,t+1); add_high(a,5,t,t+1)
    # A late simultaneous pair and a separate high still pending at power interruption.
    for ch in (0,4):
        add_high(a,ch,24701,24715)
    add_high(a,3,25097,len(a))
    gaps={15100:(15130,'gate mask'),18050:(18120,'DMA overflow')}
    # The next boot starts with an input already high.
    b=bytearray(2400)
    add_high(b,3,0,10)
    for ch in (0,3,4,7):
        add_high(b,ch,2200,2205)
    return [(a,gaps),(b,{})]


def independent(data, intervals, st, window, shift):
    events=[]
    pairs=[]
    exposure=[0,0]
    for start,end in intervals:
        rises=[[],[]]
        prev=0
        for t in range(start,end):
            bits=data[t] & ~prev
            prev=data[t]
            for j,bit in enumerate((st,st+4)):
                if bits&(1<<bit):
                    rises[j].append(t); events.append((t,bit))
        upper,lower=rises
        for j,s in enumerate((0,shift)):
            exposure[j]+=max(0,end-start-2*window-s)
        for t in upper:
            for kind,s in enumerate((0,shift)):
                if start<=t-s-window and t+window<end:
                    n=bisect_right(lower,t-s+window)-bisect_left(lower,t-s-window)
                    if n: pairs.append((t,st,kind,n))
    return events,pairs,exposure


def reference_widths(data, intervals, channel):
    counts=[0]*FIELDS
    pending=0
    for start,end in intervals:
        tick=start
        while tick<end:
            if not data[tick] & (1<<channel):
                tick+=1
                continue
            first=tick
            while tick<end and data[tick] & (1<<channel):
                tick+=1
            if tick<end:
                counts[bisect_left(UPPER_TICKS,tick-first)]+=1
            elif end==len(data):
                pending=1
            else:
                counts[CENSORED]+=1
    return counts,pending


def replay(widths):
    primary=[]
    hist=[]
    for boot,(data,gaps) in enumerate(source(),1):
        array=StationArray(arm_low=2000,max_high=100,widths=widths)
        for s in array.scorers: s.raw_capacity=1
        rises=[]; pairs=[]
        n=len(data)
        while array.tick<n:
            t=array.tick
            if t in gaps:
                end,why=gaps[t]
                if why=='DMA overflow':
                    ring=BlockRing(2)
                    assert not ring.publish(3)
                array.gap(end)
                continue
            before=[(s.counts[0],s.counts[4],s.prompt[0],s.delayed[0]) for s in array.scorers]
            array.sample(data[t])
            for st,s in enumerate(array.scorers):
                for j,v in enumerate((s.counts[0],s.counts[4])):
                    if v!=before[st][j]: rises.append((t,st+4*j))
                for kind,v in enumerate((s.prompt[0],s.delayed[0])):
                    delta=v-before[st][2+kind]
                    if delta: pairs.append((t-s.window,st,kind,delta))
        if widths:
            pending=[int(t is not None) for t in array.widths.start]
            rows=array.widths.records(boot,10,n)
            assert decode_snapshot(list(reversed(rows))+rows[:2])==((boot,n,0),array.widths.counts,pending)
            for ch in range(8):
                assert sum(array.widths.counts[ch])+pending[ch]==sum(c==ch for _,c in rises)
            hist.append(dict(counts=[r.copy() for r in array.widths.counts],pending=pending))
        # An abrupt reset can only recover the last persisted snapshot. The pending
        # bit represents an unknown width and no falling edge crosses boot identity.
        array.gap(n)
        expected_rises=[]; expected_pairs=[]
        for st,s in enumerate(array.scorers):
            e,p,exposure=independent(data,s.intervals,st,s.window,s.shift)
            expected_rises+=e; expected_pairs+=p
            assert exposure==s.exposure
            if widths:
                for ch in (st,st+4):
                    counts,pending=reference_widths(data,s.intervals,ch)
                    assert (counts,pending)==(hist[-1]['counts'][ch],hist[-1]['pending'][ch])
        assert sorted(rises)==sorted(expected_rises) and sorted(pairs)==sorted(expected_pairs)
        primary.append(dict(rises=rises,pairs=pairs,exposure=[s.exposure for s in array.scorers],
                            station_live=[g.valid_ticks for g in array.gates],suspect=array.suspect,
                            raw_drops=[s.raw_dropped for s in array.scorers],
                            intervals=[s.intervals for s in array.scorers],snapshot=array.checkpoint()))
    return primary,hist


def phase_sweep(widths,phases=2000):
    """Count sample grid high times using actual start and stop transitions."""
    rows=[]
    for duration in widths:
        h=Counter()
        for i in range(phases):
            start=(i+.5)/phases
            # Consecutive 1 MHz samples at integer ticks. Test both boundaries on the sampled line.
            bits=[int(start<=t<start+duration) for t in range(math.ceil(duration)+3)]
            if not any(bits):
                h[0]+=1; continue
            a=bits.index(1); b=bits.index(0,a)
            h[b-a]+=1
        mean=sum(n*c for n,c in h.items())/(phases-h[0]) if h[0]<phases else None
        scatter=(sum(c*(n-mean)**2 for n,c in h.items() if n)/(phases-h[0]))**.5 if mean is not None else None
        assert abs(h[0]/phases-max(0,1-duration))<=1.001/phases
        assert all(abs(n-duration)<1 for n in h if n)
        rows.append(dict(input_us=duration,phases=phases,misses=h[0],
                         detected_width_ticks={k:h[k] for k in sorted(h) if k},mean_detected_ticks=mean,sd_detected_ticks=scatter))
    return rows


def codec_checks():
    corrupt=PulseWidths()
    corrupt.transition(0,3,0,1)  # Falling without an admitted rise.
    corrupt.transition(0,6,1,0)
    corrupt.transition(0,9,1,0)  # Missing fall between admitted rises.
    corrupt.transition(0,9,0,1)  # Unresolvable duration.
    assert corrupt.counts[0][CENSORED]==2 and sum(corrupt.counts[0])==2
    width=PulseWidths(generation=3)
    # A completed width may cross checkpoints or DMA blocks within a valid interval.
    width.transition(0,4094,1,0)
    mid=width.records(7,10,4096)
    assert decode_snapshot(mid)[2][0] and sum(decode_snapshot(mid)[1][0])==0
    width.transition(0,4104,0,1)
    out=width.records(7,58,4110)
    assert sum(width.counts[0])==1 and width.counts[0][bisect_left(UPPER_TICKS,10)]==1
    assert decode_snapshot(out[:-1]) is None
    p=Decoder()
    for row in snapshot(7,0,4110,10,[1]*36):
        p.add(row)
    for broken in [mid[:1]+out[1:], [out[0][:-1]+('0' if out[0][-1]!='0' else '1')]]:
        try: decode_snapshot(broken)
        except ValueError: pass
        else: raise AssertionError('Invalid optional group accepted')
        assert p.complete(7,10)==[1]*36
    changing=StationArray(arm_low=1,widths=True)
    changing.sample(0); changing.sample(1)
    old=changing.change_width_generation(1)
    changing.sample(0); changing.sample(1); changing.sample(0)
    assert changing.scorers[0].counts[0]==2 and old.counts[0][CENSORED]==1
    assert sum(changing.widths.counts[0])==1 and changing.widths.counts[0][0]==1
    # A bounded pair history fault ends acquisition until a real gap and fresh low qualification.
    for enabled in (False,True):
        a=StationArray(arm_low=1,widths=enabled)
        a.sample(0)
        a.scorers[0].score_capacity=1
        a.sample(1)
        try: a.sample(17)
        except BufferError: pass
        else: raise AssertionError('Expected primary history overflow')
        a.gap(20); a.sample(0); a.sample(1); a.sample(0)
        assert a.scorers[0].counts[0]==2 and a.scorers[0].counts[4]==0
        if enabled: assert a.widths.counts[0][CENSORED]==1 and a.widths.counts[0][0]==1


def timing():
    report={}
    for label,spacing in [('sparse',2000),('burst',40)]:
        tape=bytearray(12000)
        for t in range(120,11900,spacing):
            for ch in (0,1,4,5): add_high(tape,ch,t,t+4+ch%3)
        records={False:[],True:[]}
        for repeat in range(7):
            for on in ((False,True) if repeat%2==0 else (True,False)):
                a=StationArray(arm_low=3,widths=on)
                t=perf_counter_ns()
                for m in tape: a.sample(m)
                records[on].append((perf_counter_ns()-t)/1e6)
        report[label]=dict(ticks=len(tape),accepted_rises=sum(sum(s.counts) for s in a.scorers),
                           median_ms_widths_off=median(records[False]),median_ms_widths_on=median(records[True]),
                           median_paired_delta_ms=median(b-a for a,b in zip(records[False],records[True])))
    return report


def tests():
    off,_=replay(False)
    on,hist=replay(True)
    assert on==off
    a,b=on
    assert (2400,4) in a['rises'] and (12400,0,1,1) in a['pairs']
    assert (13400,1,0,1) in a['pairs'] and not any(t==13600 and k==0 for t,_,k,_ in a['pairs'])
    assert sum(3190<=t<=3215 and ch==1 for t,ch in a['rises'])==1
    assert sum(3290<=t<=3320 and ch==1 for t,ch in a['rises'])==2
    phased=Counter(c for t,c in a['rises'] if 6500<=t<9100)
    assert phased=={0:32,1:64,2:64,4:40,5:64,6:64}
    assert a['suspect']==[(0,21100,21201)] and sum(a['raw_drops'])>0
    assert all(hist[0]['counts'][ch][CENSORED]==1 for ch in (0,4,6,7))
    assert hist[0]['pending'][3]==1 and not any(hist[1]['pending'])
    assert not any(t==0 for t,_ in b['rises'])
    codec_checks()
    def fingerprint(events):
        return hashlib.sha256(json.dumps(events,separators=(',',':')).encode()).hexdigest()
    return dict(primary_equal=True,boots=[dict(rising_edges=len(r['rises']),
        singles_by_channel=[sum(ch==c for _,ch in r['rises']) for c in range(8)],
        rising_timestamp_sha256=fingerprint(r['rises']),pair_timestamp_sha256=fingerprint(r['pairs']),
        prompt_pairs=sum(n for _,_,k,n in r['pairs'] if k==0),delayed_pairs=sum(n for _,_,k,n in r['pairs'] if k==1),
        station_live_ticks=r['station_live'],prompt_delayed_live_ticks=r['exposure'],suspect=r['suspect'],
        raw_detail_masks_dropped=sum(r['raw_drops']),censored=[c[CENSORED] for c in h['counts']],pending=h['pending'])
        for r,h in zip(on,hist)],logging=logging_budget())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--timing',action='store_true')
    parser.add_argument('--width-us',type=float,nargs='+',help='Isolated analog model widths for a phase sweep')
    args=parser.parse_args()
    result=tests()
    if args.width_us: result['phase_sweep']=phase_sweep(args.width_us)
    if args.timing: result['desktop_timing']=timing()
    print(json.dumps(result,indent=2))
