#!/usr/bin/env python3
"""Lightweight Protocol Buffers encoder/decoder."""
import struct, sys
def encode_varint(v):
    r = []
    while v > 0x7F: r.append((v & 0x7F) | 0x80); v >>= 7
    r.append(v & 0x7F); return bytes(r)
def decode_varint(data, pos):
    r = 0; s = 0
    while pos < len(data):
        b = data[pos]; pos += 1; r |= (b & 0x7F) << s; s += 7
        if not (b & 0x80): break
    return r, pos
def encode_field(num, val):
    if isinstance(val, str):
        tag = encode_varint((num << 3) | 2); data = val.encode()
        return tag + encode_varint(len(data)) + data
    tag = encode_varint((num << 3) | 0); return tag + encode_varint(val)
def decode_msg(data):
    fields = {}; pos = 0
    while pos < len(data):
        tag, pos = decode_varint(data, pos); fn = tag >> 3; wt = tag & 7
        if wt == 0: fields[fn], pos = decode_varint(data, pos)
        elif wt == 2:
            ln, pos = decode_varint(data, pos); fields[fn] = data[pos:pos+ln]; pos += ln
            try: fields[fn] = fields[fn].decode()
            except: pass
    return fields
if __name__ == "__main__":
    msg = encode_field(1, "Hello") + encode_field(2, 42) + encode_field(3, "World")
    print(f"Encoded: {msg.hex()} ({len(msg)} bytes)")
    print(f"Decoded: {decode_msg(msg)}")
