from json import dumps
def lucialang(s):
 assert s.endswith('\n')
 text=dumps(s[:-1],ensure_ascii=False)[1:-1].replace('\\"',r'\x22').replace("'",r'\x27')
 return "import std::io::{println}\nprintln('"+text+"')\n"
wrap={'lucialang':lucialang}
labels={'lucialang':['Lucia','st1020/lucia-lang']}
def register(reg):
 reg('lucialang',"teamrustmp",[],[('import std::io::{println}\nprintln(6*7)', '42\n'), ('import std::io::{println}\nprintln("Hi")', 'Hi\n'), ('import std::io::{println}\nprintln("a\\nb")', 'a\nb\n')],'github.com/st1020/lucia-lang')
