import json
def arabiali(s):
 assert s.endswith('\n')
 return 'قول('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'arabiali':arabiali}
labels={'arabiali':['Arabi (Badawi)','alibadawi25/Arabi-Programming-Language-with-Ai']}
def register(reg):
 reg('arabiali','python',['-B','/tools/minearabi/run.py'],[('خلي س = ٦\nقول(س * ٧)\n','٤٢\n'),('اطبع("مرحبا")\n','مرحبا\n'),(arabiali('a"b\\q\nπ\n'),'a"b\\q\nπ\n')],'github.com/alibadawi25/Arabi-Programming-Language-with-Ai/tree/a5721ddfb0a650a8735835286361ba1933ce43dc')
