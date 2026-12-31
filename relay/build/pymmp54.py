import json
def macer(s):
 assert s.endswith('\n')
 return 'func main() -> Void { print('+json.dumps(s[:-1],ensure_ascii=False)+'); }\n'
wrap={'macer':macer}
labels={'macer':['Macer','MathCraft497/macer']}
def register(reg):
 reg('macer','python',['-B','/tools/pymmp54/run.py'],[('func main() -> Void { print(6 * 7); }\n','42\n'),('func inc(n: Int) -> Int { return n + 1; } func main() -> Void { print(inc(8)); }\n','9\n'),(macer('a"b\\n\n'),'a"b\\n\n')],'github.com/MathCraft497/macer')
