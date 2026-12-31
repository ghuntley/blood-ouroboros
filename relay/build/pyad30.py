def celeratas(s):
 assert s.endswith("\n")
 text=s[:-1].replace('\\','\\\\').replace('\n','\\n').replace('\t','\\t')
 return "scribe("+""" + "'" + """.join("'"+t+"'" for t in text.split("'"))+")\n"
wrap={'celeratas':celeratas}
labels={'celeratas':['Celeratas','finnmattis/Celeratas']}
def register(reg):
 reg('celeratas','python',['-B','/tools/pyad30/run.py'],[('scribe(6 * 7)','42\n'),('scribe(III + II)','V\n'),(celeratas('a"b\nc\n'),'a"b\nc\n')],'github.com/finnmattis/Celeratas')
