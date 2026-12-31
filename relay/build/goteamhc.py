from goteaml import line
import re
def rth(s):
 def token(k):
  if k=='"':return "'\"'"
  if k==chr(92):return '"\\n" "n" strings/cut drop drop'
  return '"'+k+'"'
 parts=[token(k) for k in re.split(r'(["\\])',line(s)) if k]
 while len(parts)>1:
  parts=[parts[i]+' '+parts[i+1]+' strings/concat' if i+1<len(parts) else parts[i] for i in range(0,len(parts),2)]
 return parts[0]+'\n'
wrap={'rth':rth}
labels={'rth':['rth','gyreas/rth']}
def register(reg):
 reg('rth','goteamhcrth',[],[('6 7 *','42\n'),('"abcdef" "d" strings/cut drop drop','abc\n'),(rth('a"b\\c\n'),'a"b\\c\n')],'github.com/gyreas/rth')
