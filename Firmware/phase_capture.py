#!/usr/bin/env python3
"""Ideal sample phase coverage for representative modeled pulse widths.

Pulse durations are inputs, not measured discriminator guarantees.
"""
import argparse
import math


def hit(start,width,period,phase):
    # Samples t = phase + k*period. Strict right endpoint matches [start,end).
    k=math.ceil((start-phase)/period)
    return phase+k*period < start+width


def run(phases=100000):
    print('Sample model: shared grid, ideal rectangular comparator outputs, no synchronizer or analog noise.')
    print('Widths are illustrative linear-model outputs; proximity to threshold, hysteresis and noise are not bounded.')
    for hz in (100000,500000,1000000):
        period=1e6/hz
        print(f'\n{hz:,}/s: sample {period:g} us; packed DMA {hz/1e6:g} MB/s; 4096-byte block {4096/hz*1000:.3f} ms; theoretical CPU cycles/sample {50e6/hz:g}')
        print(f'±50 us discrete window: {2*round(50/period)+1} bins, {(2*round(50/period)+1)*period:g} us effective width.')
        for label,u,l in [('1.01x',1.29,1.54),('1.2x',5.46,6.51),('2x',10.20,12.25)]:
            for offset in (0.,period/2):
                upper=lower=both=0
                for i in range(phases):
                    phase=(i+.5)*period/phases
                    a=hit(0,u,period,phase); b=hit(offset,l,period,phase)
                    upper+=a; lower+=b; both+=a and b
                print(f'{label}, lower edge offset {offset:g} us: U {upper/phases:.4f}, L {lower/phases:.4f}, both {both/phases:.4f}; independent product {(upper*lower)/(phases*phases):.4f}')
        # Any one isolated glitch is also sampled with probability width/period.
        glitch=min(1.,.5/period)
        print(f'An isolated 0.5 us false glitch is captured in {glitch:.3f} of phases; no input transition cannot create an edge in the ideal digital model.')

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--phases',type=int,default=100000)
    a=p.parse_args()
    if a.phases<100: p.error('at least 100 phases')
    run(a.phases)
