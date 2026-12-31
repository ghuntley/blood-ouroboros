import json
def sproutaarav(s):
 assert s.endswith('\n')
 return 'print '+json.dumps(s[:-1],ensure_ascii=False).replace('{',r'\{').replace('}',r'\}')+';\n'
wrap={'sproutaarav':sproutaarav}
labels={'sproutaarav':['Sprout (Aarav10)','Aarav10/sprout']}
def register(reg):
 reg('sproutaarav','python',['-B','/tools/goteampyqto/sproutaarav.py'],[('let n = 6; print "value={n * 7}";','value=42\n'),('let m = {"x": [4, 9]}; print m["x"][-1];','9\n'),(sproutaarav('a"b\nc\\d{n}\n'),'a"b\nc\\d{n}\n')],'github.com/Aarav10/sprout')
