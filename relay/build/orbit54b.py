import re
def bussinx(s):
 assert s.endswith('\n')
 parts=[]
 for x in re.findall(r'[^"\\]+|["\\]',s[:-1]):
  if x=='"':parts.append('q')
  elif x=='\\':parts.append('b')
  else:parts.append('"'+x.replace('\n',r'\n').replace('\t',r'\t').replace('\r',r'\r')+'"')
 return 'mf q be charat(bson.stringify({x:0}),1) rn\nmf b be charat(bson.stringify({x:"\\n"}),6) rn\nwaffle(strcon('+','.join(parts)+'))\n'
wrap={'bussinx':bussinx}
labels={'bussinx':['Bussin X','Independent declaration and builtin subset / CPython WASI']}
def register(reg):
 reg('bussinx','python',['-B','/tools/orbit54b/bx.py'],[
 ('lit n be 6 rn\nn betimes 7 rn\nwaffle(n)','42\n'),
 ('mf x be "boat" rn\nwaffle(strcon(charat(x,1),charat(x,2)))','oa\n'),
 ('lit k be 10 rn\nk beplus 2 rn\nwaffle(k minus 3)','9\n'),
 (bussinx('hello "one"\\path\nnext\n'),'hello "one"\\path\nnext\n')],'esolangs.org/w/index.php?title=Bussin_X&oldid=198702')
