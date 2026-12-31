from json import dumps
def kern(s):
 assert s.endswith('\n')
 return ' output('+dumps(s[:-1],ensure_ascii=False).replace(' ','"+chr(32)+"')+')\n'
wrap={'kernproto':kern}
labels={'kernproto':['Kern (alulattukasa26)','alulattukasa26/Kern-Prototype']}
def register(reg):
 reg('kernproto','python',['-B','/tools/pyiln/run.py'],[('make int n = 6\noutput n*7\n','42\n'),(kern('a"b c\nd\n'),'a"b c\nd\n')],'github.com/alulattukasa26/Kern-Prototype')
