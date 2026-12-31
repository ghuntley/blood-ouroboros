from json import dumps
def dart(s):
 assert s.endswith('\n')
 import re
 parts=re.split("(['\n\r])",s[:-1])
 return "void main(){print(["+",".join(dumps(p) if i%2 else "r'"+p+"'" for i,p in enumerate(parts))+"].join());}\n"
wrap={'dart':dart}
labels={'dart':['Dart','d4rt_rs']}
def register(reg):
 reg('dart','teamrustcs',[],[('void main(){print(6*7);}','42\n'),("void main(){print('ab');}",'ab\n'),('int fib(int n) => n < 2 ? n : fib(n-1)+fib(n-2); void main(){print(fib(10));}','55\n')],'github.com/tachibana-shin/d4rt_rs')
