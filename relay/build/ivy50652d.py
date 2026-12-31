def snigl52(s):
 assert s.endswith('\n')
 return '"'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace('%','\\%').replace('\n','\\n')+'" say\n'
wrap={'snigl52':snigl52}
labels={'snigl52':['Snigl','Postfix stack, local names, strings and rotations / CPython WASI']}
controls=[('6 7 * say','42\n'),('3 let: \'k @k dup * say','9\n'),('1 2 3 rotl say say say','1\n3\n2\n'),(snigl52('a%b"c\\n\n'),'a%b"c\\n\n')]
negative='swap'
def register(reg):reg('snigl52','python',['-B','/tools/ivy50652d/run.py'],controls,'gitlab.com/sifoo/snigl')
