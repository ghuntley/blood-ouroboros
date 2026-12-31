def component(value,methods=''):
 return 'component console\nexport Executable\nrun() = println('+value+')\n'+methods+'end\n'
def encode(s):
 assert s.endswith('\n')
 t=s[:-1].translate({34:'\\"',92:'\\\\',10:'\\n',9:'\\t',13:'\\r'})
 return component('"'+t+'"')
wrap={'fortress':encode}
labels={'fortress':['Fortress','Executable component and recursive integer functions subset / Python WASI']}
controls=[
 (component('prod(6)','prod(x:ZZ32):ZZ32 = if x < 2 then 1 else x prod(x-1) end\n'),'720\n'),
 (component('"four squared: " squared(4)','squared(n:ZZ32):ZZ32 = n n\n'),'four squared: 16\n'),
 (component('mix(7,6)','mix(a:ZZ32,b:ZZ32):ZZ32 = a b + a - b\n'),'43\n'),
 (component('if 3 > 5 then "larger" else "smaller" end'),'smaller\n'),
 (encode('a "b" \\c\n%$!\t\n'),'a "b" \\c\n%$!\t\n')]
def register(reg):
 reg('fortress','python',['-B','/tools/comet05c/fortress.py'],controls,'github.com/stokito/fortress-lang/tree/d3c194b759e6e5d3081d6dd2bb55325ae3d2ff95/ProjectFortress/demos')
