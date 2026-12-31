"""Independently parse packed slots. Compare with each nested template before execution."""
from pathlib import Path
from blocks import D,order,construct,wrap
from slotcodec import COMPRESSED,encode,DEFLATE,WIDE
import zlib
from hashlib import sha256
def expand(h,large=False):
    width=5 if large else 4
    source=bytes.fromhex(h)
    out=bytearray()
    i=0
    while i<len(source):
        if source[i]:
            out.append(source[i])
            i+=1
        else:
            if len(source)-i<width: raise ValueError("short reference")
            length=int.from_bytes(source[i+1:i+width-2],'big')
            gap=int.from_bytes(source[i+width-2:i+width],'big')
            if not 5<=length<=gap<=len(out):raise ValueError("illegal reference")
            for j in range(length):
                out.append(out[-gap])
            i+=width
    return bytes(out)
def audit(full):
    names,seed=construct(full)
    table=seed.decode().split('r#"')[1].split('"#')[0]
    pieces=table.split('X')
    raw=len(pieces)-1
    if len(pieces)!=2*len(order(full)):raise ValueError("incorrect slot count")
    for i,(_,group) in enumerate(order(full)):
        *layers,anchor=group.split()
        code=(Path(__file__).parent/'anchors'/(anchor+'.in')).read_text()
        for k in reversed(layers):code=wrap[k](code)
        if i==1:
            # Blood embeds its immediate successor, independently of the packed copy.
            def literal(name):
                marker='let '+name+' = r#"'
                return seed.decode().split(marker,1)[1].split('"#',1)[0]
            if literal('prefix')+D+literal('suffix')!=code:
                raise ValueError("Blood prefix and suffix differ from first successor")
        for side,src in enumerate(code.split(D)):
            data=src.encode()
            raw+=2*len(data)
            piece=pieces[2*i+side]
            if i in DEFLATE:
                dec=zlib.decompressobj()
                actual=dec.decompress(bytes.fromhex(piece))+dec.flush()
                if actual!=data or not dec.eof or dec.unused_data:raise ValueError((i,side,anchor))
                continue
            if (expand(piece,i in WIDE) if i in COMPRESSED else bytes.fromhex(piece))!=data:
                raise ValueError((i,side,anchor))
    return 'PASS '+str(len(names))+' '+str(len(pieces))+' '+str(raw)+' '+str(len(table))+' '+sha256(seed).hexdigest()
if __name__=='__main__':
    for bad in ('00','0006ff','00050001','6100050001','616263646500050006'):
        try:expand(bad)
        except ValueError:continue
        raise ValueError("accepted malformed reference")
    for full in (True,False):print(audit(full))
