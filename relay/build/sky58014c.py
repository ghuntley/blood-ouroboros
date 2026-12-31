import json
D='__INSERT_TABLE__'
def shift(s,n):return s.translate({i:chr(i+n) for i in range(1,127+1)})
def shift_back(s):return s.translate({i:chr(i-1) for i in range(1,129)})
def noway(binary):
 return '\n'.join(' '.join('NO WAY'+('!' if c=='1' else '?') for c in line) for line in binary.split())+'\n\n'
nohead=noway('10101 00001 0011 1000 1100 10111 01001 1110 1111')
def write(s):
 q='☀';last=0
 for c in s:
    delta=ord(c)-last;last=ord(c)
    q+='⬆'*delta+'⬇'*(-delta)+'❌'
 return q
glyphhead=write(nohead)+'❄☯⬆❌❄☮\n\n'
def second(s):
 assert s.isascii() and '\0' not in s
 return nohead+D.join(shift(t,1) for t in s.split(D))
def first(p):
 assert p.startswith(nohead)
 return glyphhead+D.join(shift_back(t) for t in p[len(nohead):].split(D))
def host(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
def dyn(d,k):return d if k=='glyph14' else shift(d,1)
wrap={'glyph14':first,'noway14':second}
prior={'ramen':host}
names={'glyph14':'GlyphCode','noway14':'NO WAY? NO WAY!'}
ids={'glyph14':145276,'noway14':188037}
labels={'glyph14':['GlyphCode','Independent glyph tape interpreter / C WASI'],'noway14':[names['noway14'],'Independent stack and queue VM / C WASI']}
bad={'glyph14':'☀☯','noway14':noway('0010')}
controls={'glyph14':[('⬆⬆⬆☯➡⬆⬆⬅⬇☮➡❌','\6'),('☀❄⬇❌\n\nB','A'),('❄➡❄❌⬅❌\n\nXY','YX')],
 'noway14':[(noway('0000111 000011 0010 1000 10110 1111'),'10'),(noway('10101 0110 1000 1000 10111 10111 1111')+'A','AA'),(noway('00000 1000 1100 00001 1000 1101 0111 0000101 1000 1110 10110 1111'),'5')]}
def register(reg):
 from urllib.parse import quote
 for k,n in names.items():
    reg(k,'sky58014c',[k],controls[k],'esolangs.org/wiki/'+quote(n.replace(' ','_'),safe='!')+'?oldid='+str(ids[k]))
