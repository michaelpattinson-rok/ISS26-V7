#!/usr/bin/env python3
"""CSV and UART traffic bound from explicitly supplied diode input rates."""
import argparse
import json
import math
from record_codec import max_rows,wire
from pulse_width import logging_budget

DAY30=2_592_000

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--response',help='read rates and illustrative dark noise from response JSON')
    p.add_argument('--case',default='initial landing cuts')
    p.add_argument('--allow-analog',action='store_true',help='allow an unsampled analog-only response scenario')
    p.add_argument('--illustrative',action='store_true',help='use 0.05/0.5 Hz example noise only, no assumed signal')
    p.add_argument('--widths',action='store_true',help='Include one optional histogram per hour for all eight inputs')
    p.add_argument('--upper-science',type=float,default=0.)
    p.add_argument('--lower-science',type=float,default=0.)
    p.add_argument('--upper-noise',type=float,default=0.)
    p.add_argument('--lower-noise',type=float,default=0.)
    p.add_argument('--sample-hz',type=int,default=1000000)
    p.add_argument('--guard-us',type=float,default=0.)
    p.add_argument('--live',type=float,default=.9)
    args=p.parse_args()
    if args.response:
        with open(args.response) as f: data=json.load(f)
        found=[r for r in data['rates'] if r['inputs']['name']==args.case]
        if len(found)!=1: p.error('response case not found or ambiguous')
        row=found[0]
        source_rate=row.get('sample_rate_hz',row['inputs'].get('sample_rate_hz'))
        if source_rate is None and not args.allow_analog: p.error('response lacks sampled-rate metadata; explicitly pass --allow-analog only for a labeled upper-bound scenario')
        if source_rate is not None and source_rate != args.sample_hz: p.error('response sample rate differs from requested capture profile; recompute response')
        args.upper_science,args.lower_science=row['particle_rates_hz'][:2]
        args.upper_noise,args.lower_noise=row['illustrative_extra_dark_hz']; args.live=row['inputs']['live']
        print(f"Response {args.case!r}; active-gap proxy {data['active_proxy_gap_mm']} mm; false rates and thresholds are illustrative.")
    if args.response and args.illustrative: p.error('choose response or illustrative')
    if args.illustrative:
        args.upper_science=0.; args.lower_science=0.
        args.upper_noise=.05; args.lower_noise=.5; args.live=.9
    if min(args.upper_science,args.lower_science,args.upper_noise,args.lower_noise,args.guard_us)<0 or args.sample_hz<=0 or not 0<=args.live<=1: p.error('invalid inputs')
    tau=args.guard_us*1e-6
    u=args.upper_science+args.upper_noise; l=args.lower_science+args.lower_noise
    ou=u/(1+u*tau); ol=l/(1+l*tau)
    aggregate=4*(ou+ol)
    # Independent random uniform phases and rates, with no edge correlation:
    # expected occupied sample ticks. It is a scenario, not a lower bound.
    if max(ou,ol)>=args.sample_hz: p.error('rate outside sampling model')
    occupied=args.sample_hz*(1-(1-ou/args.sample_hz)**4*(1-ol/args.sample_hz)**4)
    n=math.ceil(aggregate*DAY30*args.live)
    rows=max_rows(); s=len(rows['S']); t=len(rows['T']); c=len(rows['C']); e=len(rows['E'])
    baseline=DAY30//60*(26*s+2*t+2*c)+30*(4*c+len(rows['B'])+len(rows['G']))
    nfixed=DAY30//60*30+30*6
    csv=baseline+n*e
    uart=csv+n*(len(wire([rows['E']]))-e)+nfixed*(len(wire([rows['S']]))-s)
    if args.widths:
        extra=logging_budget()
        csv+=extra['csv_30_days']
        uart+=extra['uart_30_days_one_row']
        print(f"Hourly widths add {extra['csv_30_days']:,} CSV bytes and {extra['uart_30_days_one_row']:,} individually flushed UART bytes.")
    print(f'Per-channel raw Hz U/L {u:.6f}/{l:.6f}; guard-model output {ou:.6f}/{ol:.6f}.')
    print(f'Sample clock {args.sample_hz:,}/s; tick and UTC correlation must be recorded per run.')
    print(f'Aggregate accepted edges {aggregate:.3f}/s; independent-phase occupied samples about {occupied:.3f}/s.')
    print(f'Conservative one-row-per-edge {n:,} rows, 30 d at live {args.live:.3f}: {csv:,} CSV bytes; {uart:,} UART bytes with each row flushed separately.')
    print(f'500 kbaud 8N1 raw physical maximum 50,000 bytes/s: at 128-byte CSV E rows <= {50000/e:.1f} rows/s before all framing/service traffic; at 195-byte individual flush <= {50000/len(wire([rows["E"]])):.1f} rows/s. This is not measured service throughput.')
    print('Whole-run means, independent timing and fixed guard are planning assumptions. Multi-edge masks reduce rows; correlated pickup, retries, provider metadata and nonstationarity change traffic. If detail saturates, report omission and maintain proven counters or mark capture unknown.')

if __name__=='__main__': main()
