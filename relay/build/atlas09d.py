import re
def rigc(s):
 assert '\r' not in s
 def quote(t):
  return t.replace('\\','\\\\').replace('{','{{').replace('}','}}').replace('"','\\"').replace('\n','\\n').replace('\t','\\t')
 chunks=[quote(t) for t in re.split(r'\\(?=[nrtav])',s)]
 return 'func main { print("'+'\\\\");print("'.join(chunks)+'"); }\n'
wrap={'rigc':rigc}
labels={'rigc':['RigC','RigC functions and loops subset / CPython WASI']}
ref='github.com/RigCLang/rigc-lang/tree/5e6dd2ea5e76ae713a15c33e381625b6084c7832'
tests=[('func main {var x = 7; print("{}", x*6);}\n','42'),('func main {for(var i=1;i<=6;i++) if(i%2==0) print("{} ",i);}\n','2 4 6 '),('func pair(x: Int32){print("{}:{}",x,x+1);} func main { pair(6); }\n','6:7'),(rigc('a"b{c}\\n\\d\n'),'a"b{c}\\n\\d\n')]
def register(reg):
 reg('rigc','python',['-B','/tools/atlas09d/rig.py'],tests,ref)
