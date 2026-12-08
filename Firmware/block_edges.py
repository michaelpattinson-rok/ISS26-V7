#!/usr/bin/env python3
"""Desktop block-transition reference, not deployed host code."""
from random import Random
from time import perf_counter

TABLES=tuple(bytes(0 if j==i else 1 for j in range(256)) for i in range(256))


def blocks(data, block_size=4096, initial=0):
    previous=initial
    for offset in range(0,len(data),block_size):
        block=data[offset:offset+block_size]
        pos=0
        while pos<len(block):
            next_change=block[pos:].translate(TABLES[previous]).find(b'\x01')
            if next_change<0: break
            pos+=next_change
            current=block[pos]
            yield offset+pos, current & ~previous, previous & ~current
            previous=current
            pos+=1


def scalar(data,initial=0):
    previous=initial
    for t,current in enumerate(data):
        if current!=previous:
            yield t,current & ~previous,previous & ~current
            previous=current


def tests():
    r=Random(921); data=bytearray(1000000); mask=0
    for i in range(len(data)):
        if r.random()<.002: mask ^= 1<<r.randrange(8)
        data[i]=mask
    # Force changes on either side of a DMA boundary.
    data[4095]=255; data[4096]=0
    t=perf_counter(); expected=list(scalar(data)); scalar_s=perf_counter()-t
    t=perf_counter(); actual=list(blocks(data)); blocks_s=perf_counter()-t
    assert actual==expected
    assert list(blocks(bytes([255,255,0,0,255]),2))==list(scalar(bytes([255,255,0,0,255])))
    print(f'Block edges: 1,000,000 masks, {len(actual)} transitions, exact scalar agreement including block boundaries.')
    noisy=bytes([0,255])*50000
    t=perf_counter(); noisy_ref=list(scalar(noisy)); noisy_scalar=perf_counter()-t
    t=perf_counter(); noisy_out=list(blocks(noisy)); noisy_blocks=perf_counter()-t
    assert noisy_out==noisy_ref
    print(f'Chattering 100,000 masks, {len(noisy_out)} transitions: scalar {noisy_scalar:.6f}s; block {noisy_blocks:.6f}s. Repeated slicing makes this desktop routine worst-case expensive.')
    print(f'Local Python wall time scalar {scalar_s:.6f}s; block {blocks_s:.6f}s. This is not device timing or a throughput guarantee.')

if __name__=='__main__': tests()
