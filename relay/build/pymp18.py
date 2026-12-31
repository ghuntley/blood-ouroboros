def shape(rows):
 n=len(rows)
 return '\n'.join('.'*(n-i-1)+r.ljust(2*i+1,'.')+'.'*(n-i-1) for i,r in enumerate(rows))
def triangularity(s):
 import re
 assert s.endswith('\n')
 rows=['']
 for i,segment in enumerate(re.split('(["\r\n])',s[:-1])):
  if i%2:
   while len(rows)<2:rows.append('')
   rows.append(')'+str(ord(segment))+'c')
  else:
   pos=0
   while pos<len(segment):
    end=pos+2*len(rows)-1
    rows.append('"'+segment[pos:end]+'"')
    pos=end
 while len(rows)<2:rows.append('')
 rows.append('W""J')
 return shape(rows)
wrap={'triangularity':triangularity}
labels={'triangularity':['Triangularity','Mr-Xcoder/Triangularity']}
tests=[(shape(['',')42']),'42\n'),(shape(['','','"ab"R']),'ba\n'),(shape(['',')7',')2+']),'9\n'),(triangularity('a"b\nc\n'),'a"b\nc\n')]
def register(reg):
 reg('triangularity','python',['-B','/tools/pymp18/run.py'],tests,'github.com/Mr-Xcoder/Triangularity/tree/d9305cffa4cd1c8f1258195ae8489d8859d2c640')
D='__INSERT_TABLE__'
def parts(s):
 import re
 rows=['']
 for i,seg in enumerate(re.split('(["\r\n])',s)):
  if i%2:
   if len(rows)<2:rows.append('')
   rows.append(')'+str(ord(seg))+'c')
  else:
   pos=0
   while pos<len(seg):
    end=pos+2*len(rows)-1
    rows.append('"'+seg[pos:end]+'"')
    pos=end
 return rows
class Dynamic(str):
 def replace(self,a,b,*args):
  if a!=D:return super().replace(a,b,*args)
  from math import ceil,sqrt
  return shape(self.left+['"'+b[i*i:(i+1)**2]+'"' for i in range(ceil(sqrt(len(b))))]+self.right)
def dynamic(s):
 if D not in s:return triangularity(s)
 assert s.endswith('\n'), (repr(s[-40:]),len(s))
 a,b=s[:-1].split(D)
 obj=Dynamic(D)
 obj.left=parts(a)
 obj.right=parts(b)+['W""J']
 return obj
def generator(obj):
 if not isinstance(obj,Dynamic):
  import teamjsmineuzb
  return teamjsmineuzb.whenjs(obj)
 import json
 def literal(rows):
  return '['+','.join("'"+json.dumps(s,ensure_ascii=False)[1:-1].replace('{',r'\x7b').replace('}',r'\x7d').replace('\\"',r'\x22').replace("'",r'\x27')+"'" for s in rows)+']'
 return ("function once(){let d='"+D+"',r="+literal(obj.left)+",q='\\x22';for(let i=0;i*i<d.length;i++)r.push(q+d.slice(i*i,(i+1)*(i+1))+q);r=r.concat("+literal(obj.right)+");std.out.puts(r.map((s,i)=>'.'.repeat(r.length-1-i)+s.padEnd(2*i+1,'.')+'.'.repeat(r.length-1-i)).join('\\n'))}\n")
wrap.update(triangularity=dynamic,whenjs=generator)
