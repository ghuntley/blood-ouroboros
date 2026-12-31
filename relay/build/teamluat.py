import json
def main(expr):
 return 'namespace Relay using System class Program function Main() Output:Write('+expr+') return 0 end end\n'
def quill(s):return main(json.dumps(s,ensure_ascii=False))
wrap={'quillbrian':quill}
labels={'quillbrian':['Quill (brianush1)','brianush1/quill-lang']}
def register(reg):
 reg('quillbrian','lua',['/tools/teamluat/quillbrian.lua'],[(main('6 * 7'),'42'),(main('"hello":ToUppercase()'),'HELLO'),(quill('a"b\'c\n'),'a"b\'c\n')],'github.com/brianush1/quill-lang')
