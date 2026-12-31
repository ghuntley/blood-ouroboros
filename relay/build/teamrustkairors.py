import json
def kairors(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'kairors':kairors}
labels={'kairors':['Kairo (Chloemlla)','Chloemlla/kairo']}
def register(reg):
 reg('kairors','teamrustkairors',[],[('fun add(x: Int, y: Int) -> Int = x + y\nprint(add(12,30))','42\n'),('name = "世界"\nprint("Hello ", name, "!")','Hello 世界!\n'),('print(7*8)','56\n')],'github.com/Chloemlla/kairo')
