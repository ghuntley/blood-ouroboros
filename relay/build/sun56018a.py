import json
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Program(str):pass
def misc(s):
 assert s.isascii()
 out=Program('1'+D.join(table(t,'misch18') for t in s.split(D))+'\n')
 out.target=s
 return out
def kql(s):
 return 'print text=strcat("1 44 ",strcat_array(unicode_codepoints_from_string('+json.dumps(s.target)+')," 44 "))\n'
def radial(c):
 if c in abc:
  i=abc.index(c)-9
  if i>=0:i+=1
  return ('^' if i>0 else 'v')*abs(i)+'.'+('v' if i>0 else '^')*abs(i)
 return '+'*ord(c)+'.'+'-'*ord(c)
def table(s,k):
 if k=='misch18':return s.translate({ord(c):' 44 '+str(ord(c)) for c in set(s)})
 if k=='ring18':return s.translate({ord(c):radial(c) for c in set(s)})
 raise KeyError(k)
# Origin for output is radius 9. A scratch register at radius 9 is used for non-table bytes.
def ring(s):
 assert s.isascii()
 prefix='^'.join('+'*ord(c) for c in abc[:9]+chr(0)+abc[9:])+'v'*8
 out=Program(prefix+D.join(table(t,'ring18') for t in s.split(D)))
 out.target=s
 return out
from collections import Counter
def cf(s):
 raw=s.target
 letters=[c for c,k in Counter(raw.replace(D,'')).most_common() if c not in abc]
 alphabet='$&*,/:;<=>ABEILNRST[]_ghijklmnoqrstuwxyz'
 pool=list(alphabet)+['p'+c for c in alphabet]
 lut=dict(zip(letters,pool))
 assert len(lut)==len(letters)
 compressed=D.join(t.translate(str.maketrans(lut)) for t in raw.split(D))
 def pack(t):return t.replace('+'*9,'(').replace('-'*9,')').replace('^','!')
 prefix=pack('^'.join('+'*ord(c) for c in abc[:9]+chr(0)+abc[9:])+'v'*8)
 keys=sorted(letters,key=lambda c:-len(lut[c]))+list(abc)
 args=['|'.join(lut.get(c,c) for c in keys),'|'.join(pack(radial(c)) for c in keys)]
 src='s=replacelist("'+compressed+'","'+args[0]+'","'+args[1]+'","|");'
 src+='s="'+prefix+'"&s;'
 return src+'s=replace(s,"(","+++++++++","all");s=replace(s,")","---------","all");writeoutput(replace(s,"!",chr(94),"all"));'
labels={'ring18':['Minitable','Hexagonal ring cells and relative motion / C17 WASI'],'misch18':['Miscmisc2','Integer machine with indirect copy and sign branches / CPython WASI']}
wrap={'ring18':ring,'cfscript':cf,'misch18':misc,'kql':kql}
refs={'misch18':'esolangs.org/w/index.php?title=Miscmisc2&oldid=124496','ring18':'esolangs.org/w/index.php?title=Minitable&oldid=151975'}
controls={
 'misch18':[('1 , H , i 44 33','Hi!'),('1 43 40 2 0 38 4 9 44 0','*'),('1 45 66 1 0 38 4 9 44 0','A'),('1 63 -1 0 5 44 66','B')],
 'ring18':[('+'*66+'-.','A'),('^'+'+'*65+'/'+'+'*66+'.\\.','BA'),('+'*65+'^'+'+'*66+'.#.','BA')],
 'kql':[('print x=strcat_array(unicode_codepoints_from_string("aΔ"),",")','97,916\n'),('print s=replace_string("aaa","a","z")','zzz\n')],
 'cfscript':[('writeoutput(replacelist("book","b,o","l,e"));','leek'),('writeoutput(replace("aaa","a","B","all"));','BBB'),('writeoutput(repeatString("Hi",3));','HiHiHi')]}
bad={'misch18':'1 44 bad','ring18':'*','cfscript':'writeoutput(replace("abc","","q","all"));','kql':'print a=strcat_array(3,"a")'}
def register(reg):
 import atlas12d,atlas17g
 def upgraded(k,vm,args,examples,ref):
  reg(k,vm,['-B','/tools/sun56018a/'+k+'.py'],examples+controls[k],ref)
 atlas12d.register(upgraded);atlas17g.register(upgraded)
 reg('ring18','sun56018a',[],controls['ring18'],refs['ring18'])
 reg('misch18','python',['-B','/tools/sun56018a/run.py','misch18'],controls['misch18'],refs['misch18'])
