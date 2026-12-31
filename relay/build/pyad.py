import json
def cf(s):
 assert s.endswith('\n')
 t=json.dumps(s[:-1],ensure_ascii=False)
 for k in [' ', '-', '!', 'isnot', 'FIRE','REPORTINGIN','IAMINPOSITION','FOLLOWME','KEEPYOURFIRE','HOLDYOURFIRE','WAITFORMYGO','GOGOGO','MOVEON','MOVEBACK']:
  t=t.replace(k,''.join('\\x%02x'%ord(c) for c in k))
 return 'DEFENSE POSITION!\nREPORTING IN '+t+'!\nMISSION SUCCESS!\n'
wrap={'cflang':cf}
labels={'cflang':['CF-lang','StepfenShawn/cf-lang']}
def register(reg):
 reg('cflang','python',['-B','/tools/pyad/cf/run.py'],[('DEFENSE POSITION!\nI AM IN POSITION A : 43!\nFOLLOW ME!\nMOVE BACK A!\nREPORTING IN A!\nMISSION SUCCESS!','42\n'),('DEFENSE POSITION!\nREPORTING IN "Hello-World"!\nMISSION SUCCESS!','Hello World\n')],'github.com/StepfenShawn/cf-lang')
