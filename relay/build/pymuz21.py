from goteaml import line
def viola(s):
 t=line(s)
 assert '"' not in t and '\n' not in t
 return '"'+t+'" Eco\n'
wrap={'viola':viola}
labels={'viola':['Viola (CORDEA)','CORDEA/Viola']}
def register(reg):
 reg('viola','python',['-B','/tools/pymuz21/start.py'],[('6 * 7 Eco\n','42\n'),('"hello" Eco\n"world" Eco\n','hello\nworld\n'),(viola('a\\b\n'),'a\\b\n')],'github.com/CORDEA/Viola')
