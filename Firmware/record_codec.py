#!/usr/bin/env python3
"""Proposed provider-safe rows and checkpoint decoder; desktop only."""
import struct
import zlib

MAX64 = 2**64-1
TOPIC = 'V7'
KINDS = 'BCSTGE'
WIDTH_TOPIC = 'V7W'

def value(kind, boot, seq, tick, payload, *, topic=TOPIC):
    assert topic in (TOPIC,WIDTH_TOPIC) and kind in (KINDS if topic==TOPIC else 'W')
    assert 0 <= boot < 2**128 and 0 <= seq < 2**32
    assert 0 <= tick <= MAX64 and len(payload) <= 24
    body = f'1{kind}{boot:032x}{seq:08x}{tick:016x}{payload.hex()}'
    result = body+f'{zlib.crc32(body.encode()):08x}'
    assert len(topic)+1+len(result) < 128
    return result

def parse(text, *, topic=TOPIC):
    if (topic not in (TOPIC,WIDTH_TOPIC) or len(text) < 66 or text[0] != '1'
            or text[1] not in (KINDS if topic==TOPIC else 'W')):
        raise ValueError('version, type, or length')
    try:
        expected = int(text[-8:],16)
        if zlib.crc32(text[:-8].encode()) != expected: raise ValueError('CRC')
        boot, seq, tick = int(text[2:34],16), int(text[34:42],16), int(text[42:58],16)
        payload = bytes.fromhex(text[58:-8])
    except (ValueError,UnicodeError) as e:
        raise ValueError('malformed or corrupt row') from e
    if len(payload)>24: raise ValueError('payload too long')
    return text[1],boot,seq,tick,payload

def csv_row(val, stamp=MAX64, *, topic=TOPIC):
    assert ',' not in val and '\n' not in val and '\r' not in val
    assert topic in (TOPIC,WIDTH_TOPIC) and (val[1]=='W') == (topic==WIDTH_TOPIC)
    return f'{stamp},{stamp},{topic},{val}\n'.encode()

def wire(rows):
    assert 1 <= len(rows) <= 20
    body=b''.join(rows)
    head=f'POST /api/sendDataToMemory.csv HTTP/1.0\r\nContent-Length: {len(body)}\r\n\r\n'.encode()
    length=len(head)+len(body)
    assert length <= 65535
    return b'\x11'+length.to_bytes(2,'little')+head+body

def snapshot(boot, first_seq, tick, snap_id, counters, flags=0):
    if len(counters) not in (36,52): raise ValueError('unknown snapshot schema')
    total=len(counters)//2
    if total==26 and not flags & 1 and any(counters[36:]): raise ValueError('unmarked modeled counters')
    assert first_seq+total <= 2**32 and 0 <= snap_id < 2**32
    return [value('S',boot,first_seq+i,tick,struct.pack('>IBBHQQ',snap_id,i,total,flags,*counters[2*i:2*i+2])) for i in range(total)]

class Decoder:
    def __init__(self): self.seq={}; self.fragments={}; self.invalid=set()
    def add(self,text):
        kind,boot,seq,tick,payload=parse(text)
        key=(boot,seq)
        if key in self.seq and self.seq[key] != text:
            self.invalid.add(boot); raise ValueError('conflicting sequence')
        self.seq[key]=text
        if kind in ('C','T'):
            if len(payload)!=24 or payload[0] not in (1,2): raise ValueError('bad subtype')
            if kind=='C' and payload[0]==2: decode_thresholds(payload)
            return
        if kind in ('B','G'):
            if len(payload) != 24: raise ValueError('bad metadata length')
            return
        if kind == 'E':
            if len(payload) != 8 or payload[0] == 0 or any(payload[2:]):
                raise ValueError('bad rising mask or reserved edge bytes')
            return
        if len(payload)!=24: raise ValueError('bad S length')
        sid,index,total,flags,a,b=struct.unpack('>IBBHQQ',payload)
        if total not in (18,26) or index>=total: raise ValueError('bad fragment index')
        group=(boot,sid); frag=(tick,flags,total,a,b)
        entries=self.fragments.setdefault(group,{})
        if index in entries and entries[index] != frag:
            self.invalid.add(boot); raise ValueError('conflicting fragment')
        entries[index]=frag
    def complete(self,boot,sid):
        f=self.fragments.get((boot,sid),{})
        if boot in self.invalid or not f: return None
        total=next(iter(f.values()))[2]
        if set(f)!=set(range(total)): return None
        if len({(v[0],v[1],v[2]) for v in f.values()}) != 1: return None
        values=[n for i in range(total) for n in f[i][3:]]
        if total==26 and not (next(iter(f.values()))[1] & 1) and any(values[36:]): return None
        return values

def coupon_bits(mapping):
    if len(mapping) != 4 or (sorted(mapping) != [0,1,2,3] and list(mapping) != [3,3,3,3]):
        raise ValueError('expected one of each coupon or four open control frames')
    return sum(code << (2*i) for i,code in enumerate(mapping))

def config_thresholds(generation, codes, flags, mapping):
    if len(codes)!=8 or any(not 0<=v<=65535 for v in codes):
        raise ValueError('expected eight unsigned threshold fields')
    return struct.pack('>BI8HBH',2,generation,*codes,flags,coupon_bits(mapping))

def decode_thresholds(payload):
    unpacked=struct.unpack('>BI8HBH',payload)
    mapping_bits=unpacked[-1]
    if mapping_bits & 0xff00: raise ValueError('reserved coupon bits set')
    mapping=[(mapping_bits>>(2*i))&3 for i in range(4)]
    coupon_bits(mapping)
    return unpacked[1],list(unpacked[2:10]),unpacked[10],mapping

def time_anchor(generation, monotonic, utc_ms, uncertainty_us, flags):
    return struct.pack('>BIQQHB',2,generation,monotonic,utc_ms,uncertainty_us,flags)

def max_rows():
    boot=2**128-1; tick=MAX64; seq=2**32-19
    counters=[MAX64]*36
    payloads={
      'B':struct.pack('>QQQ',MAX64,MAX64,MAX64),
      'C':struct.pack('>BIIHIHH5s',1,2**32-1,2**32-1,65535,2**32-1,65535,65535,b'\xff'*5),
      'T':struct.pack('>BIhhhHQ3s',1,2**32-1,32767,-32768,32767,65535,MAX64,b'\xff'*3),
      'G':struct.pack('>QQII',MAX64,MAX64,2**32-1,2**32-1),
      'E':struct.pack('>BB6s',255,255,b'\x00'*6),
    }
    rows={k:csv_row(value(k,boot,seq,tick,v)) for k,v in payloads.items()}
    assert len(time_anchor(2**32-1,MAX64,MAX64,65535,255))==24
    assert len(config_thresholds(2**32-1,[65535]*8,255,[0,1,2,3]))==24
    rows['S']=csv_row(snapshot(boot,seq,tick,2**32-1,counters,65535)[0])
    return rows

def tests():
    values=list(range(36)); parts=snapshot(42,10,200,5,values)
    d=Decoder()
    for p in parts[:-1]: d.add(p)
    assert d.complete(42,5) is None
    d.add(parts[0]); d.add(parts[-1]); assert d.complete(42,5)==values
    # A reset cannot complete an older boot's fragment set.
    other=snapshot(43,10,200,5,values)
    e=Decoder()
    for p in parts[:6]+other[6:]: e.add(p)
    assert e.complete(42,5) is None and e.complete(43,5) is None
    try: d.add(parts[0][:-1] + ('0' if parts[0][-1]!='0' else '1'))
    except ValueError: pass
    else: raise AssertionError('CRC corruption accepted')
    try: d.add(value('S',42,10,200,struct.pack('>IBBHQQ',5,0,18,0,99,1)))
    except ValueError: assert d.complete(42,5) is None
    else: raise AssertionError('conflicting retry accepted')
    d2=Decoder()
    config=config_thresholds(3,[10]*7+[65535],0,[2,3,0,1])
    assert decode_thresholds(config)==(3,[10]*7+[65535],0,[2,3,0,1])
    d2.add(value('C',44,1,2,config))
    open_control = config_thresholds(4,[10]*8,0,[3,3,3,3])
    d2.add(value('C',44,5,300,open_control))
    assert decode_thresholds(open_control)[3] == [3,3,3,3]
    for kind, payload in [('G',b'gap'), ('B',b'boot'), ('E',b'\x01\x00'),
                          ('E',bytes(8)), ('E',b'\x01\x00'+bytes(5)+b'\x01')]:
        try: Decoder().add(value(kind,42,1,0,payload))
        except ValueError: pass
        else: raise AssertionError('malformed record accepted')
    for bad in ([0,0,1,2],[0,1,2,4]):
        try: config_thresholds(3,[10]*8,0,bad)
        except ValueError: pass
        else: raise AssertionError('invalid coupon mapping accepted')
    bad=bytearray(config); bad[-2]=1
    try: d2.add(value('C',44,4,2,bad))
    except ValueError: pass
    else: raise AssertionError('reserved map bits accepted')
    d2.add(value('T',44,2,2,time_anchor(3,2,1000,25,0)))
    try: d2.add(value('C',44,3,2,bytes([9])+bytes(23)))
    except ValueError: pass
    else: raise AssertionError('unknown subtype accepted')
    extended=list(range(52)); xp=snapshot(50,0,500,7,extended,1)
    xd=Decoder()
    for row in xp: xd.add(row)
    assert xd.complete(50,7)==extended
    mixed=Decoder()
    for row in parts[:10]: mixed.add(row)
    for row in snapshot(42,100,200,5,extended,1)[10:]: mixed.add(row)
    assert mixed.complete(42,5) is None
    f=Decoder(); f.add(parts[0])
    try: f.add(value('S',42,999,200,struct.pack('>IBBHQQ',5,0,18,0,99,1)))
    except ValueError: pass
    else: raise AssertionError('conflicting fragment accepted')
    for row in max_rows().values():
        frame=wire([row]); assert int.from_bytes(frame[1:3],'little')==len(frame)-3
    print('Encoding/decoding: complete, missing, retry, conflicting, reset, corruption and framing checks passed.')

if __name__=='__main__': tests()
