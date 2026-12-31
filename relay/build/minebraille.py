D='__INSERT_TABLE__'
def dots(n):
 return chr(0x2800+((n&7)<<3)+((n&8)<<4)+((n>>4)&7)+((n>>1)&64))
table=[dots(i) for i in range(256)]
def bcode(raw):
 return ''.join(map(table.__getitem__,raw))
def encode(s):
 return bcode(s.encode())
def braille(s):
 assert '\0' not in s
 code=bcode([96,96,64,193,80,64,146,224,80,195,0,0])
 return code+D.join(map(encode,s.split(D)))+dots(0)+'\n'
def eztarget(s):
 a,b=s.rstrip('\n').split(D)
 lines=['x = "'+D+'"']
 for i,c in enumerate('0123456789abcdefX'):
  lines.append(f'x = replace(x,"{c}","{encode(f"5{i:02d}")}")')
 lines.append('பதிப்பி "'+a+'" + x + "'+b+'"')
 return '\n'.join(lines)+'\n'
wrap={'braille':braille}
labels={'braille':['Braille','Independent Rust tape machine']}
def register(reg):
 reg('braille','minebraille',[],[(bcode([96,69,48,224,0,60]),'A'),(bcode([97,64,17,48,224,0,32,10]),'*'),(bcode([97,64,33,48,224,0,73,8]),'A'),(braille('Hi!\n'),'Hi!\n')],'github.com/TryItOnline/braille/tree/9e176dadbc58a2393665f10a8b7605915ec7ab3e')
