"""Optional sampled high times. Primary rising edges have already been scored."""
from bisect import bisect_left
import struct

from record_codec import MAX64, WIDTH_TOPIC, csv_row, parse, value, wire


# Eleven completed width classes in sample ticks, followed by one censored count.
UPPER_TICKS = (1, 2, 3, 4, 6, 8, 12, 16, 32, 64)
CENSORED = len(UPPER_TICKS)+1
FIELDS = CENSORED+1
FRAGMENTS = 8*FIELDS//2
PAYLOAD = struct.Struct('>IBBBBQQ')


class PulseWidths:
    def __init__(self, generation=0):
        if not 0 <= generation < 2**32:
            raise ValueError('Width configuration generation out of range')
        self.generation=generation
        self.start = [None]*8
        self.counts = [[0]*FIELDS for _ in range(8)]

    def transition(self, station, tick, rise, fall):
        """Two local bits in upper, lower order. Only admitted transitions enter."""
        for slot, channel in enumerate((station,station+4)):
            bit = 1 << slot
            if fall & bit:
                start = self.start[channel]
                if start is not None:
                    width = tick-start
                    field = bisect_left(UPPER_TICKS,width) if width>0 else CENSORED
                    self.counts[channel][field] += 1
                    self.start[channel] = None
            if rise & bit:
                if self.start[channel] is not None:
                    self.counts[channel][CENSORED] += 1
                self.start[channel] = tick

    def censor_station(self, station):
        for channel in (station,station+4):
            if self.start[channel] is not None:
                self.counts[channel][CENSORED] += 1
                self.start[channel] = None

    def records(self, boot, first_seq, tick):
        """Independent hourly cumulative snapshot, including the unresolved bit per diode."""
        if not 0 <= first_seq <= 2**32-FRAGMENTS:
            raise ValueError('Width snapshot sequence out of range')
        rows = []
        for channel, fields in enumerate(self.counts):
            pending = int(self.start[channel] is not None)
            for pair in range(FIELDS//2):
                a,b = fields[2*pair:2*pair+2]
                if not 0 <= min(a,b) <= max(a,b) <= MAX64:
                    raise ValueError('Width counter exceeds 64 bits')
                payload = PAYLOAD.pack(self.generation,1,channel,pair,pending,a,b)
                rows.append(value('W',boot,first_seq+len(rows),tick,payload,topic=WIDTH_TOPIC))
        return rows


def decode_snapshot(rows):
    """Return one complete group, accept identical retries and reject mixed snapshots."""
    slots = {}
    identity = None
    pending = [None]*8
    for row in rows:
        _,boot,seq,tick,payload = parse(row,topic=WIDTH_TOPIC)
        if len(payload)!=PAYLOAD.size:
            raise ValueError('Incomplete width payload')
        generation,version,ch,pair,flag,a,b = PAYLOAD.unpack(payload)
        if version!=1 or ch>=8 or pair>=FIELDS//2 or flag>1:
            raise ValueError('Unknown width layout or channel')
        slot=ch*(FIELDS//2)+pair
        group=(boot,tick,generation,seq-slot)
        if group[-1]<0 or group[-1]>2**32-FRAGMENTS or (identity is not None and identity!=group):
            raise ValueError('Mixed width snapshots')
        identity=group
        if pending[ch] not in (None,flag) or (slot in slots and slots[slot]!=(a,b)):
            raise ValueError('Conflicting width fragments')
        pending[ch]=flag
        slots[slot]=(a,b)
    if len(slots)!=FRAGMENTS:
        return None
    flat=[n for i in range(FRAGMENTS) for n in slots[i]]
    return identity[:3], [flat[i:i+FIELDS] for i in range(0,len(flat),FIELDS)], pending


def logging_budget():
    # Hex fields have fixed lengths. Both provider timestamps use 20 decimal digits.
    group=PulseWidths().records(1,0,MAX64)
    rows=[csv_row(v,MAX64,topic=WIDTH_TOPIC) for v in group]
    batches=[rows[i:i+20] for i in range(0,len(rows),20)]
    return dict(histogram_fields_per_channel=FIELDS,rows_per_hour=FRAGMENTS,bytes_per_csv_row=len(rows[0]),
                bytes_per_hour_csv=sum(map(len,rows)),csv_30_days=720*sum(map(len,rows)),
                uart_30_days_one_row=720*sum(len(wire([row])) for row in rows),
                uart_30_days_batched=720*sum(len(wire(batch)) for batch in batches))
