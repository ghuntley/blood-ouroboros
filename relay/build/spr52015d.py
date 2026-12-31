import spr52015b as ex
import ivy50648a as iv,json
D='__INSERT_TABLE__'
a='0123456789abcdefX'
abc='GHIJKLMNOPQRSTUVW'
st='ghijklmnopqrstuvw'
def table(d):return d.translate({ord(c):' z='+q for c,q in zip(a,abc)})
def page(k,s):return k+':'+''.join(' _out->'+str(ord(t)) for t in s)+'\n'
class Frame(str):pass
def iframe(s):
 if D not in s:
  keys={c:str(i) for i,c in enumerate(sorted(set(s)))}
  return ''.join(page(k,c) for c,k in keys.items())+'index:'+s.translate({ord(c):' z='+k for c,k in keys.items()})+'\n'
 frame=s;s=frame.payload
 assert s.endswith('\n')
 left,right=s[:-1].split(D)
 digits='0123456789abcdef\n'
 def compact(t):
  r=''.join(st[digits.index(chr(int(c)))] for c in t.split('.') if c)
  assert t==''.join(str(ord(digits[st.index(c)]))+'.' for c in r)
  return r
 h=''.join(page(k,ex.table(c)) for k,c in zip(abc,a))
 h+=''.join(page(k,ex.calls(str(ord(c))+'.')) for k,c in zip(st,digits))
 h+=page('N0',frame.tail)+page('P0',frame.prefix)
 seq=compact(left)+D+compact(right)
 v=Frame(h+'index: z=P0'+seq.translate({ord(c):' z='+c for c in st})+' z=N0\n')
 v.seq=seq;v.header=h
 return v
def torch(s):
 if not isinstance(s,Frame):return iv.emit(s)
 text='def main() -> None:\n    x = "'+s.seq+'"\n'
 for c,k in zip(a+st,abc+st):
  text+='    x = x.replace("'+c+'", " z='+k+'")\n'
 return text+'    print('+json.dumps(s.header+'index: z=P0')+' + x + " z=N0")\n'
wrap={'iframe':iframe}
labels={'iframe':['Iframe','Named page traversal with _out / C WASI']}
def register(reg):
 reg('iframe','spr52015d',[],[('index: i=x i=x\nx: _out->65','AA'),('index: _out->48 z=y _out->50\ny: k=a\na: _out->49','012'),('index: i=missing v=x _out->67\nx: _self->y _out->0\ny: _out->66','BC')],'esolangs.org/w/index.php?title=Iframe&oldid=151460')
