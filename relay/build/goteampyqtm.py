import json
def quetz(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False).replace('${','$" + "{')+');\n'
wrap={'quetz':quetz}
labels={'quetz':['Quetz','jalalkouaki/quetz']}
def register(reg):
 reg('quetz','python',['-B','/tools/goteampyqtm/quetzrun.py'],[('fn mul(x, y=7) { return x*y; } print(mul(6));','42\n'),('let data = {"x": 2}; data["x"] += 3; print(data["x"]);','5\n'),(quetz('a"b\nc\\d${n}\n'),'a"b\nc\\d${n}\n')],'github.com/jalalkouaki/quetz')
