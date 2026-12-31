from json import dumps
from goteaml import line
def cyan(s):
 return "out('"+line(s).replace("'", """'+"'"+'""")+"')\n"
def uza(s):
 body=dumps(line(s),ensure_ascii=True)[1:-1].replace(chr(92)+'"', chr(92)+'u0022')
 return 'println("'+body+'")\n'
wrap={'uza':uza,'cyan':cyan}
labels={'uza':['Uza','msanlop/uza'],'cyan':['Cyan','was07/cyan']}
def register(reg):
 reg('uza','python',['-B','/tools/goteameu/uza.py'],[('println(6 * 7)','42\n'),(uza('a"b\nc\n'),'a"b\nc\n')],'github.com/msanlop/uza')
 reg('cyan','python',['-B','/tools/goteameu/cyanrun.py'],[('out(6 * 7)','42\n'),(cyan('a\'b\nc\n'),'a\'b\nc\n')],'github.com/was07/cyan')
