import json
def aryanblock(s):
 assert s.endswith('\n') and '$'+'{' not in s
 return 'start {\nprint('+json.dumps(s[:-1],ensure_ascii=False)+')\n}\n'
wrap={'aryanblock':aryanblock}
labels={'aryanblock':['AryanBlock','Aryan-bit-ui/AryanBlock']}
def register(reg):
 reg('aryanblock','python',['-B','/tools/pyad40/run.py'],[('let x = 7\nprint(x * 6)','42\n'),('start {\nprint(2 + 3)\n}','5\n'),(aryanblock('a"b\'c\\d\nx\n'),'a"b\'c\\d\nx\n')],'github.com/Aryan-bit-ui/AryanBlock')
