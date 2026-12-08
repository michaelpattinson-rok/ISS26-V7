#!/usr/bin/env python3
"""Phase sweep on a discrete fine grid, independent of host hardware."""

def observed(period,high,low,phase,events=8):
    # The output consists of equal high and low intervals; the input starts
    # after a low lead-in. Check all rising transitions except the endpoint.
    start=2*period; stop=start+events*(high+low)+2*period
    def level(t):
        if t<start or t>=start+events*(high+low): return 0
        return int((t-start)%(high+low)<high)
    prev=0; n=0
    for t in range(phase,stop,period):
        cur=level(t); n+=bool(cur and not prev); prev=cur
    return n

def tests():
    for period in (10,): # units are microseconds in the 100 kHz example
        assert all(observed(period,30,30,p)==8 for p in range(period))
        assert any(observed(period,9,30,p)<8 for p in range(period))
        assert any(observed(period,30,9,p)<8 for p in range(period))
    # 0.1 us fine grid, 1 us period: 3 us high and low always observed.
    assert all(observed(10,30,30,p)==8 for p in range(10))
    assert any(observed(10,9,30,p)<8 for p in range(10))
    print('1 MHz phase sweep: 3/3 us passed; 0.9 us high has missed cases.')
    print('Sampling phase sweep: 30/30 us passed; 9 us high and low each have missed/merged cases at 100 kHz.')

if __name__=='__main__': tests()
