import arc53835a as m
def pairs(code):
 assert len(code)%2==0
 return ''.join(code[i:i+2] for i in range(len(code)-2,-1,-2))
def emit(i):
 digits=''.join('#2' if c=='1' else '#' for c in bin(i)[2:])
 return pairs('1'+'#'*(1-len(digits)%2)+digits+'34')
def text(s):
 return s[::-1].translate({ord(c):emit(ord(c)) for c in set(s)})
def make(s):return m.made(s,'^0'+m.D.join(text(x) for x in s.split(m.D)[::-1])+'!0')
def vim(p):
 body,rules=m.pack(p.raw,emit)
 # Reverse the plain stream before translating. Multi-symbol tokens would reverse too.

 def adapt(k):return k[::-1]
 return ("let x = join(reverse(split('"+body+r"', '\zs')), '')"+'\n'+''.join("let x = substitute(x, '\\V"+adapt(k)+"', '"+(v[::-1] if k in m.A else v)+"', 'g')\n" for k,v in rules)+"call writefile(['^0' .. x .. '!0'], '/dev/stdout', 'b')\n")
wrap={'struffa35':make}
labels={'struffa35':['Struffoli','Paired reverse instruction schedule, stack and accumulator operations']}
tests=[(pairs('!00012#&'),'6'),(pairs('!010002&'),'4'),(pairs('!01'+'#2'*6+'#34^0'),'~')]
def register(reg):
 reg('struffa35','python',['-B','/tools/arc53835a/struff.py'],tests,'esolangs.org/w/index.php?title=Struffoli&oldid=90165')
