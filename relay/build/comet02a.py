import re
def encode(s):
 lines=s.split('\n')
 out=[]
 for idx,t in enumerate(lines):
  if idx==len(lines)-1 and not t:break
  if '\r' in t:raise ValueError()
  for x in re.split(r'(?<==)(?=_!)|(?<=<)(?=[+*/-]?[ifsv?!]-)',t):
   if x:out.append('out:text/'+x.rstrip(' ' )+'=_!'*(len(x)-len(x.rstrip(' '))))
  if idx<len(lines)-1:out.append('out:line/')
 return '\n'.join(out)+'\n'
wrap={'stula':encode}
labels={'stula':['StuLa','Variables, I/O and functions / CPython WASI']}
def register(reg):
 reg('stula','python',['-B','/tools/comet02a/stula.py'],[
 ('v<i-6\nv<*i-7\nout:text/=v!\n','42'),
 ('func/<<pair>>\n..[0] and [1]\n<<>>\nv<!-pair & tea & milk\nout:line/=v!\n','tea and milk\n'),
 ('a<s-x\na<+s-y\nb<v-a\ndestroy #a\nout:text/=b!\n','xy'),
 (encode('=_! <i-22  \n\nλ"\\'),'=_! <i-22  \n\nλ"\\')],'https://github.com/SanoHD/StuLa/tree/5c870f072b59c183accf13a8158514cb62ed8b02')
