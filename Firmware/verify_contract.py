#!/usr/bin/env python3
"""Run desktop contract checks and calculate serialized byte budgets."""
from record_codec import max_rows, wire, tests as codec_tests
from capture_model import tests as capture_tests
from station_gate import tests as gate_tests, array_tests
from health_boot_check import tests as health_tests
from check_pio import tests as pio_tests
from check_sampling import tests as sampling_tests
from block_edges import tests as block_tests
from check_widths import tests as width_tests

DAY30 = 30*86400

def budget():
    rows = max_rows()
    print('Max-width CSV row bytes:', ' '.join(f'{k}={len(v)}' for k,v in rows.items()))
    print('One-row transport bytes:', ' '.join(f'{k}={len(wire([v]))}' for k,v in rows.items()))
    # Every minute: 26 counter fragments, two time/temperature fragments,
    # and two configuration/integrity fragments.
    # Daily four config and one boot-equivalent metadata rows, plus one
    # conservative gap report per day. Edge rate is aggregate rows/second.
    checkpoint = 26*len(rows['S']) + 2*len(rows['T']) + 2*len(rows['C'])
    fixed = DAY30//60*checkpoint + 30*(4*len(rows['C'])+len(rows['B'])+len(rows['G']))
    for name, rate in [('low',1),('mid',10),('burst',100)]:
        n = DAY30*rate
        csv = fixed+n*len(rows['E'])
        # Upper transport bound: each row flushed individually. No retries.
        frame_overhead = (DAY30//60)*(26*(len(wire([rows['S']]))-len(rows['S'])) + 2*(len(wire([rows['T']]))-len(rows['T'])) + 2*(len(wire([rows['C']]))-len(rows['C'])))
        frame_overhead += 30*(4*(len(wire([rows['C']]))-len(rows['C'])) + len(wire([rows['B']]))-len(rows['B']) + len(wire([rows['G']]))-len(rows['G']))
        frame_overhead += n*(len(wire([rows['E']]))-len(rows['E']))
        print(f'{name} {rate}/s: CSV {csv:,} bytes; UART one-row flush {csv+frame_overhead:,} bytes; retries excluded')


if __name__ == '__main__':
    codec_tests(); capture_tests(); gate_tests(); array_tests(); health_tests(); pio_tests(); sampling_tests(); block_tests()
    width_tests()
    print('Optional widths preserve primary edges, timestamped pairs and live exposure across both boots.')
    budget()
