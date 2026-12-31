def encode(s):
 # Keep each literal delimiter out of its own body.
 return '\no("\\H")\n'.join('o(\\H'+t+'\\H)' for t in s.split('\\H'))+'\n'
wrap={'reaph':encode}
labels={'reaph':['Reaph','Reaph functions and arithmetic expressions / CPython WASI']}
controls=[('f(i) = i + 1\no(f(4))','5'),('area(x,y) = x \\times y\no(area(7,6))','42'),('o("Hello World!")','Hello World!'),(encode('X"y\\H\\\n'),'X"y\\H\\\n')]
def register(reg):
 reg('reaph','python',['-B','/tools/pulse23a.py'],controls,'esolangs.org/w/index.php?title=Reaph&oldid=201852')
