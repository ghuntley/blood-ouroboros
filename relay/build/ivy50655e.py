from ivy50655d import dynamic as queue
D='__INSERT_TABLE__'
def dynamic(d):return queue(d)[::-1]
def emit(s):
 assert s.endswith('\n') and not any(c.isspace() for c in s[:-1])
 return '_aX aXY _YZ'+s[:-1][::-1].replace(D[::-1],D)
wrap={'deque155':emit}
labels={'deque155':['155 bytes :D','Two-symbol dictionary and rotating deque / CPython WASI']}
negative='aa'
def register(reg):
 reg('deque155','python',['-B','/tools/ivy50655e/main.py'],[
 ('_aB','a_\n'),('_aB aBC','_\n'),('_aX aXY _YZcba','abc\n'),('_aBa aBCc _CD','ac\n')],'esolangs.org/wiki/155_bytes_:D')
