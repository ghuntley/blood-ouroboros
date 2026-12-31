import spr52048c as old
D='__INSERT_TABLE__'
freq='achoO \n'
start=''.join('+2 1'+('' if i<3 else '+0 1'*ord(freq[i-3]) if i<10 else '+0 2') for i in range(1,128))
def encode(s):
 return s.translate({i:'#'+str(freq.index(chr(i))+3 if chr(i) in freq else i) for i in range(10,128)})
def cell(s):
 assert s.isascii() and min(map(ord,s))>=10
 return start+D.join(map(encode,s.split(D)))+'\n'
def table(d):return encode(old.table(d,'achoo48'))
def objs(s):
 a,b=s[:-1].split(D)
 v="v := '"+D+"'. "
 for x,y in zip('0123456789abcdefX','GHIJKLMNPQRSTUVWX'):
  v+="v := v stringByReplacingOccurrencesOfString:'"+x+"' withString:'"+y+"'. "
 for x,y in zip('0123456789abcdefX','GHIJKLMNPQRSTUVWX'):
  v+="v := v stringByReplacingOccurrencesOfString:'"+y+"' withString:'"+table(x)+"'. "
 return v+"stdout println: (('"+a+"' stringByAppendingString:v) stringByAppendingString:'"+b+"'). \n"
wrap={'cellarg15':cell}
prior={'objs48':objs}
labels={'cellarg15':['CellArg','Indirect arithmetic and Unicode output / C WASI']}
def register(reg):
 reg('cellarg15','arc53815b',[],[('+ 2 1+ 2 1+ 2 2+ 2 1+ 2 2# 2','\n'),('+2 1'*65+'#2+2 1#2','AB'),('+2 1'*33+'+2 2-2 1#2','A')],'esolangs.org/w/index.php?title=CellArg&oldid=107054')
