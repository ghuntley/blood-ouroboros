import json
def emit(s):
 assert s.endswith('\n')
 a=0;buf=[]
 for c in s[:-1]:
  if c in '+-&^|<>~*(),.\n"\\' or not buf:
   v=ord(c);buf.append('+'*(v-a)+'-'*(a-v)+'.');a=v
  else:buf.append(c)
 return ''.join(buf)+'\n'
wrap={'bl48':emit}
labels={'bl48':['BinaryLanguage','Three-register arbitrary-precision machine subset / QuickJS']}
def register(reg):
 reg('bl48','qjs',['--std','--script','/tools/arc49748f.js'],controls,'esolangs.org/wiki/BinaryLanguage')
controls=[('++++++~+<+.', 'A'), ('+++~+++++++<.', '8'), ('++(-)+++++~+<.', ' '), ('+++~+++++++<+^.', ':')]
negative='(+++'
