import compactcsl,string
from collections import Counter
def chars(s):return '&'.join('CHAR('+str(ord(c))+')' for c in s)
def sub(expr,key,val):return 'SUBSTITUTE('+expr+','+chars(key)+','+chars(val)+')'
def compress(s):
 if len(s)<10000:return '"'+s+'"'
 alphabet=[c for c in string.ascii_letters if c not in s]
 common=Counter(s.split('E'))
 rules=[]
 for v,n in common.most_common(len(alphabet)):
  if n<100 or len(v)<2 or len(v)>60:continue
  if '"' in v or '$' in v:continue
  token=alphabet.pop();old=v+'E'
  if s.count(old)<70:continue
  s=s.replace(old,token);rules.append((token,old))
 expr='"'+s+'"'
 for token,v in reversed(rules):expr=sub(expr,token,v)
 return expr
def expr(s):
 assert s.endswith('\n') and '"' not in s
 pre,post=s[:-1].split(compactcsl.marker)
 mid='"'+compactcsl.marker+'"'
 for key,code in compactcsl.codes.items():mid=sub(mid,key,code)
 return compress(pre)+'&'+mid+'&'+compress(post)+'\n'
wrap={}
labels={}
def register(reg):pass
def formula(s):
 assert s.startswith('main = "') and s.endswith('"\n')
 return '"main = "&CHAR(34)&'+expr(s[8:-2]+'\n')[:-1]+'&CHAR(34)\n'
