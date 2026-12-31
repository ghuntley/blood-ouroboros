from json import dumps
def cera(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'import std.io\nmain :: fn() do\n io.println('+dumps(s,ensure_ascii=False)+')\nend\n'
wrap={'cera':cera}
labels={'cera':['Cera','PureshadeLabs/CeraLang']}
def register(reg):
 reg('cera',"teamrustiu",[],[('import std.io\nmain :: fn() do\n 6 * 7 |> io.println\nend', '42\n'), ('import std.io\nmain :: fn() do\n io.println("Hi")\nend', 'Hi\n'), ('import std.io\nmain :: fn() do\n io.println("a\\nb")\nend', 'a\nb\n')],'github.com/PureshadeLabs/CeraLang')
