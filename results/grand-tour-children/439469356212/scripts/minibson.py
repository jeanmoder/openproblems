"""Minimal read-only BSON decoder (enough for a mongodump of plain documents).
Written for this case so that no third-party package is needed."""
import struct, datetime

class ObjectId(str):
    pass

def _cstring(b, i):
    j = b.index(b'\x00', i)
    return b[i:j].decode('utf-8', 'replace'), j + 1

def _doc(b, i, as_array=False):
    (n,) = struct.unpack_from('<i', b, i)
    end = i + n - 1
    i += 4
    out = [] if as_array else {}
    while i < end:
        t = b[i]; i += 1
        key, i = _cstring(b, i)
        if t == 0x01:
            (v,) = struct.unpack_from('<d', b, i); i += 8
        elif t == 0x02 or t == 0x0D or t == 0x0E:
            (ln,) = struct.unpack_from('<i', b, i); i += 4
            v = b[i:i + ln - 1].decode('utf-8', 'replace'); i += ln
        elif t == 0x03:
            v, i = _doc(b, i)
        elif t == 0x04:
            v, i = _doc(b, i, as_array=True)
        elif t == 0x05:
            (ln,) = struct.unpack_from('<i', b, i); i += 5
            v = bytes(b[i:i + ln]); i += ln
        elif t == 0x06 or t == 0x0A:
            v = None
        elif t == 0x07:
            v = ObjectId(b[i:i + 12].hex()); i += 12
        elif t == 0x08:
            v = bool(b[i]); i += 1
        elif t == 0x09:
            (ms,) = struct.unpack_from('<q', b, i); i += 8
            v = 'date:%d' % ms
        elif t == 0x10:
            (v,) = struct.unpack_from('<i', b, i); i += 4
        elif t == 0x11:
            (v,) = struct.unpack_from('<Q', b, i); i += 8
        elif t == 0x12:
            (v,) = struct.unpack_from('<q', b, i); i += 8
        elif t == 0x13:
            v = 'decimal128:' + bytes(b[i:i + 16]).hex(); i += 16
        elif t == 0x0B:
            p, i = _cstring(b, i); o, i = _cstring(b, i); v = '/%s/%s' % (p, o)
        elif t == 0xFF or t == 0x7F:
            v = None
        else:
            raise ValueError('unsupported BSON type 0x%02x at %d (key %r)' % (t, i, key))
        if as_array:
            out.append(v)
        else:
            out[key] = v
    if b[end] != 0:
        raise ValueError('bad document terminator')
    return out, end + 1

def iter_documents(buf):
    i = 0
    n = len(buf)
    while i < n:
        d, i = _doc(buf, i)
        yield d
