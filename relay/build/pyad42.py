def charcoal(s):
 assert s.endswith('\n') and s.isascii() and '\n' not in s[:-1]
 return '→'+s
wrap={'charcoal':charcoal}
labels={'charcoal':['Charcoal','somebody1234/Charcoal']}
def register(reg):
 reg('charcoal','python',['-B','/tools/pyad42/run.py'],[('←abc','cba\n'),('↓abc','a\nb\nc\n'),('→test','test\n')],'github.com/somebody1234/Charcoal')
