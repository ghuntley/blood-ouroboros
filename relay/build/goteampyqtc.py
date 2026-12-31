import json
def simammar(s):
 assert s.endswith('\n')
 return '{"text":'+json.dumps(s[:-1],ensure_ascii=False)+'} / "text"\n'
wrap={'simammar':simammar}
labels={'simammar':['SimpleScript (Ammar)','Ammar-Raneez/SimpleScript']}
def register(reg):
 reg('simammar','python',['-B','/tools/goteampyqtc/runner.py'],[('({"x":6} * {"y":7}) / "y" * 6','42\n'),('IF 4 > 2 THEN 17 ELSE 8','17\n'),(simammar('a"b\nc\n'),'a"b\nc\n')],'github.com/Ammar-Raneez/SimpleScript')
