from urllib.parse import quote
from collections import Counter
D='__INSERT_TABLE__'
abc='0123456789Xabcdef'
class Program(str):pass
def step(n):return 'la'*n+'al'*(-n)
def init():
 # For each selector i, set cell i to codepoint k and cell i+k to -(i+k).
 # The two jumps after output return to cell 0.
 return ''.join('lafa'+step(ord(c))+'fa'+step(-ord(c)-i)+'fa' for i,c in enumerate(abc,1))+step(-8)
def token(c):
 d=abc.index(c)-8
 return step(d)+'fa.fafa'+step(-d)
def table(s,k):
 if k=='talksky33':return s
 return s.translate({ord(c):token(c) for c in abc})
def static(x,n):
 out=[]
 for c in x:
  out.append(step(ord(c)-n)+'.')
  n=ord(c)
 return ''.join(out),n
def fal(s):
 assert s.isascii()
 a,b=s.split(D)
 p,n=static(a,0)
 q,_=static(b,9)
 u=Program(p+step(-n)+init()+D+q+'!\n')
 u.raw=s
 return u
def q(s):return 'quote'+s+'quote'
def lit(x):
 # Dictionary substitution on repeated arithmetic instructions.
 keys='ABCDEFGHIJKLMNOPQRSTUVXYZ'
 rev=[]
 for n in (64,16,4):
  for op in ['la','al']:
   t=op*n
   if t in x:
    marker=keys[len(rev)]
    x=x.replace(t,marker);rev.append((marker,t))
 return q(x)+''.join('.replace('+q(k)+','+q(t)+')' for k,t in reversed(rev))
def source(x):
 # Preserve punctuation and spaces across the documented speech substitutions.
 import re
 return q(re.sub(r'quote|comma|space|equals|zero|one|two|three|four|five|six|seven|eight|nine|bike|[^!-~]|["\\]',lambda m:''.join(chr(92)+'x%02x'%ord(y) for y in m.group()),x))
def deltas(x):
 return 'quotequote.join(quotelaquote*(ord(b)-ord(a))+quotealquote*(ord(a)-ord(b))+quote.quote spacefor spacex spacein space['+source(x)+'] spacefor spacea,b spacein spacezip(x,x[1:]))'
def talk(s):
 a,b=s.raw.split(D)
 lut='{'+','.join(q(c)+':'+q(token(c)) for c in abc)+'}'
 x=deltas(chr(0)+a)+'+'+lit(step(-ord(a[-1]) if a else 0)+init())+'+quotequote.join(map('+lut+'.get,'+q(D)+'))+'+deltas(chr(9)+b)+'+quote!quote'
 return 'push '+x+' after that pop'
parents={'xduce16':'talksky33 falasky33'}
wrap={'talksky33':talk,'falasky33':fal}
records={
'talksky33':('TalkingHead','github.com/PlaceReporter99/talking-head/tree/ab5491a3c6073d26ffa7710abbe524db7646765f','transcript command normalization, stack, indexed pop, hex, restricted expressions',[
 ('push six*seven after that pop','42\n'),
 ('push bite 4142 after that push quoteZquote after that pop zero after that pop','AB\nZ\n'),
 ('push quoteabquote.replace(quoteaquote,quotecquote)*2 after that pop','cbcb\n')],'pop'),
'falasky33':('Falafel','esolangs.org/w/index.php?title=Falafel&oldid=185186','signed tape and relative calls with saved pointers, arithmetic, output and halt',[
 ('la'*65+'.la.!','AB'),
 ('la'*5+'fa'+'la'*70+'.!','F'),
 ('al'*189+'.!','C')],'?')}
labels={k:[v[0],v[0]+' '+v[2]+' subset / QuickJS WASI'] for k,v in records.items()}
def register(reg):
 for k,(n,url,_,tests,bad) in records.items():
  reg(k,'qjs',['--std','--script','/tools/sky58033b/main.js',k],tests,url)

def stateflow(s):
 # Character vector literals keep the unchanged Switch output loop compact.
 # Apostrophes use numeric construction because this Stateflow subset does
 # not implement escaped quotes in literals.
 from spr52016a import sf
 text=sf(s)
 a,b=s.raw.split(D)
 if not s.raw.isascii() or any(c in s.raw for c in '\r\n'):return text
 def vec(t):
  import re
  return ' '.join(('char(['+' '.join(str(ord(c)) for c in part)+'])' if ord(part[0]) in (34,39,92) else "'"+part+"'") for part in re.findall(r"""["'\\]+|[^"'\\]+""",t))
 return "Emit\nen: s = ["+vec(a)+" '"+D+"' "+vec(b)+"];\n"+text.split('\n',2)[2]
