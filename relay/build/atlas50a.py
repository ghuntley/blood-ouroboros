from json import dumps
def fx(s):
 assert s.isascii()
 text=dumps(s).replace('{',r'\{').replace('}',r'\}')
 return 'def text: String = '+text+';\nprint("{text}");\n'
wrap={'fxscript50':fx}
labels={'fxscript50':['JavaFX Script','Local JavaFX Script console subset / CPython WASI']}
controls=[('var a: Integer = 6;\na = a*7;\nprintln("n={a}");','n=42\n'),('def name="hi";\nprintln("{name}{name}");','hihi\n'),('def x=17;\nprintln(x mod 5);','2\n'),(fx('a"b\\c{z}\n'),'a"b\\c{z}\n')]
def register(reg):reg('fxscript50','python',['-B','/tools/atlas50a/fx.py'],controls,'rosettacode.org/wiki/Sierpinski_triangle#JavaFX_Script')
