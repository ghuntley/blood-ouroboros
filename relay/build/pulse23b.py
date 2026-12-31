import json
def main(s):
 return '#include "Cello.h"\nint main(int argc, char **argv) {\n'+s+'\nreturn 0;\n}\n'
def encode(s):
 return main('var msg = $S('+json.dumps(s,ensure_ascii=False)+');\nprint("%s", msg);')
wrap={'cello':encode}
labels={'cello':['Cello','Cello boxed values, arrays and generic iteration / CPython WASI']}
controls=[(main('println("Hello %s!", $S("World"));'),'Hello World!\n'),(main('var a = new(Array, Int, $I(7), $I(2)); foreach (x in a) { print("%i", x); }'),'72'),(main('var a = new(Array, String, $S("red"), $S("blue")); println("%s", get(a, $I(1)));'),'blue\n'),(encode('x %s\\y\n"abc"'),'x %s\\y\n"abc"')]
def register(reg):
 reg('cello','python',['-B','/tools/pulse23b.py'],controls,'github.com/orangeduck/Cello')
