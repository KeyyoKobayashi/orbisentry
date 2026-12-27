from pathlib import Path
import struct, zlib
def chunk(kind, data):
    return struct.pack("!I",len(data))+kind+data+struct.pack("!I",zlib.crc32(kind+data)&0xffffffff)
def icon(n):
    rows=[]
    for y in range(n):
        row=bytearray([0])
        for x in range(n):
            a,b=x*192/n,y*192/n
            border=False
            for top in (42,104):
                if 40<=a<=152 and top<=b<=top+46:
                    border = a<48 or a>144 or b<top+8 or b>top+38 or (56<=a<=74 and top+19<=b<=top+27)
            row.extend((118,183,255) if border else (25,31,42))
        rows.append(row)
    data=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack("!2I5B",n,n,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(rows)))+chunk(b"IEND",b"")
    Path(f"web/public/icon-{n}.png").write_bytes(data)
for size in (192,512): icon(size)
