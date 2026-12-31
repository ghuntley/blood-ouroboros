class Code(str):pass
def encode(s):
 assert '[' not in s and ']' not in s and s.endswith('\n')
 x=Code(' [$] ['+s[:-1].replace('\n','] \n [$] [')+'] \n')
 x.payload=getattr(s,'payload',None)
 return x
wrap={'praces34':encode}
labels={'praces34':['( )','Praces [ ] linked bracket expressions and local rewrites / CPython WASI']}
controls=[(encode('hello world\n'),'hello world\n'),(' [$] [ [x]a] \n',' [x]xa\n'),(' [$] [[a]b] \n','[b]a\n'),(' [42] [$] \n','42\n')]
negative=' [$] \n'
def register(reg):reg('praces34','python',['-B','/tools/arc49734d/run.py'],controls,'esolangs.org/w/index.php?title=(_)&oldid=197841')
