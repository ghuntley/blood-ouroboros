from json import dumps
def orni(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print '+dumps(s,ensure_ascii=False)+';\n'
wrap={'orni':orni}
labels={'orni':['Orni','LucasConstantino92/orni-lang']}
def register(reg):
 reg('orni',"teamrustlt",[],[('func mul(num: int, scale: int = 7) -> int {return num*scale;} print mul(6);', '42\n'), ('print "Hi";', 'Hi\n'), ('print "a\\nb";', 'a\nb\n')],'github.com/LucasConstantino92/orni-lang')
