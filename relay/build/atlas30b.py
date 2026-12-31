import json
def encode(s):
 assert s.endswith('\n') and '${' not in s
 return 'def main() = {\n  val message = '+json.dumps(s[:-1],ensure_ascii=False)+'\n  message.println\n}\n'
wrap={'effekt':encode}
labels={'effekt':['Effekt','Typed functions and expression subset / CPython WASI']}
controls=[('def fact(n: Int): Int = if (n <= 1) 1 else n * fact(n - 1)\ndef main() = { println(fact(5)) }','120\n'),('def triple(x: Int): Int = x * 3\ndef main() = { val z = 7.triple()\nz.show.println }','21\n'),('def main() = { val txt = if (2 > 1) "yes" else "no"\nprintln(txt) }','yes\n'),(encode('A "B" \\c\nd\n'),'A "B" \\c\nd\n')]
def register(reg):
 reg('effekt','python',['-B','/tools/atlas30b.py'],controls,'effekt-lang.org/tour/functions')
