from json import dumps
def davis_p(s):
 assert s.endswith('\n') and '"' not in s
 return 'output "'+s[:-1]+'"\n'
def somonscript(s):
 assert s.endswith('\n')
 t=dumps(s[:-1],ensure_ascii=False)[1:-1].replace(chr(92)+'"',r'\u0022').replace("'",r'\u0027')
 return "чоп('"+t+"');\n"
wrap={'davis_p':davis_p}
labels={'davis_p':['Simple Interpreter (ccdavis)','ccdavis/simple_interpreter']}
def register(reg):
 reg('davis_p','teamrustdavis',[],[('let x := 6; output x * 7','42\n'),('func add(x: Int, y: Int) -> Int { return x + y }; output add(x: 3, y: 4)','7\n'),('output "Hello"','Hello\n')],'github.com/ccdavis/simple_interpreter')
