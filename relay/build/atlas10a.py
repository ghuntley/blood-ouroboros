import json
def unit(code):
 return 'import x10.io.Console; public class Relay { public static def main(args:Rail[String]):void { '+code+' } }\n'
def x10(s):
 assert s.isascii() and all(ord(c)>=32 or c in '\t\n\r\f\b' for c in s)
 return unit('val text = '+json.dumps(s)+'; Console.OUT.print(text);')
wrap={'x10':x10}
labels={'x10':['X10','Independent single-place X10 subset / QuickJS']}
def register(reg):
 reg('x10','qjs',['--std','--script','/tools/atlas10a.js'],[
 (unit('var n = 0; for (i in 1..6) { n = n + i; } Console.OUT.println(n * 2);'),'42\n'),
 (unit('val a = 8; if (a % 2 == 0) Console.OUT.print("even"); else Console.OUT.print("odd");'),'even'),
 (unit('finish async Console.OUT.print("go"); Console.OUT.println("!");'),'go!\n'),
 (x10('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/x10-lang/x10')
