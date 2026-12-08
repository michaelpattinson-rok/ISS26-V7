#!/usr/bin/env python3
"""Transparent sensitivity arithmetic; no detector or ISS data measured."""
import argparse
import math

DAY30=2_592_000

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--upper-hz',type=float,default=0.)
    p.add_argument('--lower-hz',type=float,default=0.)
    p.add_argument('--exposure',type=float,default=.9)
    p.add_argument('--sample-hz',type=int,default=1000000)
    p.add_argument('--guard-us',type=float,default=0.)
    p.add_argument('--signal',type=float,default=0.)
    p.add_argument('--gap-mm',type=float,default=0.)
    args=p.parse_args()
    if min(args.upper_hz,args.lower_hz,args.guard_us,args.signal)<0 or args.sample_hz<=0 or not 0<=args.exposure<=1: p.error('invalid inputs')
    seconds=DAY30*args.exposure; tau=args.guard_us*1e-6
    # Independent stationary Poisson, nonparalyzable fixed guard; rates are
    # input rates, not counts measured after the guard.
    ru=args.upper_hz/(1+args.upper_hz*tau)
    rl=args.lower_hz/(1+args.lower_hz*tau)
    print('Explicit scenario: 30 d, science gap input',args.gap_mm,'mm; live',args.exposure,'; signal count',args.signal)
    print('Gap is a label only; signal and rates must be recomputed externally for this geometry.')
    print('Input/output Hz: upper',round(args.upper_hz,6),round(ru,6),'lower',round(args.lower_hz,6),round(rl,6))
    print('Guard-only live fractions:',round(1/(1+args.upper_hz*tau),6),round(1/(1+args.lower_hz*tau),6))
    for half_us in (10,20,30,50):
        h=round(half_us*args.sample_hz/1e6)
        width=(2*h+1)/args.sample_hz
        print(f'±{h} ticks: {width*1e6:.3f} us binned width, {ru*rl*width*seconds:,.1f} independent accidental pairs')
    signal=args.signal; a=ru*rl*(2*round(50*args.sample_hz/1e6)+1)/args.sample_hz*seconds
    if signal>0: print('Illustrative equal-arm 80% detectable fractional difference:',round(2.802*math.sqrt(2*(signal+2*a))/signal,4))
    print('For correlated inputs or time-varying rates, use per-bin measured rates and measured delayed windows; do not multiply mission means.')
    veto_width=(2*round(50*args.sample_hz/1e6)+1)/args.sample_hz
    for veto in (10.,100.,381.):
        print(f'Optional anti-coincidence veto: independent {veto:g} Hz veto input across {veto_width*1e6:g} us retains {math.exp(-veto*veto_width):.5f} before true multi-station hits; no such veto is adopted.')

if __name__=='__main__': main()
