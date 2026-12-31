import json,re
def hprog(s):
 return 'Programa: app\nAlgoritmo:\n'+s+'\nFinalgoritmo\nFinprograma\n'
def haiven(s):
 assert s.endswith('\n')
 return hprog('\n'.join('Escribir '+json.dumps(x,ensure_ascii=False)+';' for x in re.split(r'(?<=\\)(?=[tn\'"])',s) if x))
wrap={'haiven':haiven}
labels={'haiven':['HAI','asdrubalivan/interprete-hai']}
def register(reg):
 reg('haiven','python',['-B','/tools/minehai/run.py'],[(hprog('Escribir 6 * 7;'),'42'),(hprog('Escribir 4 + 3;'),'7'),(haiven('π"b\\q\nπ\n'),'π"b\\q\nπ\n')],'github.com/asdrubalivan/interprete-hai/tree/6dcff4300954414dd7f5bbcb22a4700351bdc5af')
