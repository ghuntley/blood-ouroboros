import json
def main(code):
 return 'public class Main { function main(String argV[], Int argC) @ Void => { '+code+' } }\n'
def emit(s):
 assert s.isascii() and '\0' not in s
 return main('print('+json.dumps(s)+', final_output = "")')
labels={'srivijaya':['SrivijayaScript','SrivijayaScript object and method subset / CPython WASI']}
wrap={'srivijaya':emit}
def register(reg):
 reg('srivijaya','python',['-B','/tools/orbit38d/svj.py'],[
 ('class Box (w: Int,h: Int) { function area(this,w,h) @ Int => { return w*h } } '+main('Box r=Box(6,7) print(r.area(r.w,r.h))'),'42\r\n'),
 ('class Pair (a: Int,b: Int) {function add(this) @ Int => { return this.a+this.b } } '+main('Pair x=Pair(4,9) print(x.add(),final_output="!")'),'13!'),
 (main('Int n = 4 + 2 * 3 print("a",n,"b",seperator=":",final_output="\\n")'),'a:10:b\n'),
 (main('String word = "word" print(word, argC)'),'word 0\r\n'),
 (emit('x\\n"q"\t\n!'),'x\\n"q"\t\n!')],
 'esolangs.org/w/index.php?title=SrivijayaScript&oldid=181062')
