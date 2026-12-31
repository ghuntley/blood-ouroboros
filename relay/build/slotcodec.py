"""Compress only pairs whose predecessor decodes LZ copies. Numbered from zero."""
import collections,zlib,functools
# Blood embeds group 1 directly. Its stored copy supports independent replay.
DEFLATE={1,5,11,20}|set(range(23,512))
COMPRESSED={0,2,3,4,6,7,8,9,10,12,13,14,15,16,17,18,19,21,22}
WIDE={2,3,4,6,7,8,9,10,12,13,14,15,16,17,18,19,21,22}
def search_previous(s):
 # First match in reversed history equals the nearest nonoverlapping
 # match in the original interval. Use forward search for long runs.
 reverse=s[::-1]
 def last(piece,low,i):
  j=reverse.find(piece[::-1],len(s)-i,len(s)-low)
  return -1 if j<0 else len(s)-j-len(piece)
 return last

@functools.lru_cache(maxsize=128)
def wide(s):
 last=search_previous(s)
 out=bytearray()
 i=0
 while i<len(s):
  low=max(i-65535,0)
  end=min(65535,len(s)-i,i)
  j=last(s[i:i+6],low,i) if end>=6 else -1
  if j<0:
   assert s[i]
   out.append(s[i]);i+=1;continue
  n=6
  while n<end:
   k=min(n*2,end)
   pos=last(s[i:i+k],low,i)
   if pos<0:end=k-1;break
   n,j=k,pos
  while n<end:
   k=(n+end+1)//2
   pos=last(s[i:i+k],low,i)
   if pos<0:end=k-1
   else:n,j=k,pos
  d=i-j
  out.extend((0,n>>8,n&255,d>>8,d&255))
  i+=n
 return bytes(out)
def encode(i,data):
 if i in DEFLATE or i >= 23:return zlib.compress(data,9).hex()
 if i in COMPRESSED and (not data or 0 in data):
  raise ValueError("compressed sources must be nonempty and NUL free")
 if i in (8,10,14,15,16,17,18,19,21) and not data.isascii():
  raise ValueError("byte-to-character decoder requires ASCII")
 return (wide(data) if i in WIDE else pack(data) if i in COMPRESSED else data).hex()
def decode(i,s):
 b=bytes.fromhex(s)
 if i in DEFLATE or i >= 23:return zlib.decompress(b)
 return unpack(b,i in WIDE) if i in COMPRESSED else b
@functools.lru_cache(maxsize=128)
def pack(s):
 last=search_previous(s)
 out=bytearray()
 i=0
 while i<len(s):
  # A match costs four bytes. The source interval ends before i.
  # Search for a full-length match first, then bisect the prefix length.
  low=max(i-65535,0)
  end=min(255,len(s)-i,i)
  j=last(s[i:i+5],low,i) if end>=5 else -1
  if j<0:
   out.append(s[i])
   if not s[i]:out.append(0)
   i+=1
   continue
  n=5
  while n<end:
   k=end if end==255 and n==5 else (n+end+1)//2
   pos=last(s[i:i+k],low,i)
   if pos<0:end=k-1
   else:n,j=k,pos
  d=i-j
  out.extend((0,n,d>>8,d&255))
  i+=n
 return bytes(out)
def unpack(x,longcopy=False):
 b=bytearray()
 it=iter(x)
 for c in it:
  if c:b.append(c)
  else:
   n=next(it)*256+next(it) if longcopy else next(it)
   if not n and not longcopy:b.append(0);continue
   d=next(it)*256+next(it)
   assert 5<=n<=d<=len(b)
   b+=b[len(b)-d:len(b)-d+n]
 return bytes(b)
