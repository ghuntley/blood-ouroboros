def noida(s):
 assert s.endswith('\n')
 return ''.join('print : ['+line.replace(':',r'\:')+']\n' for line in s[:-1].split('\n'))+'done\n'
wrap={'noida':noida}
labels={'noida':['Noida','saka29/Noida-Interpreter']}
def register(reg):
 reg('noida','python',['-B','/tools/pymmp62/run.py'],[('print : math .6 * .7\ndone\n','42\n'),('new : a\nset : $a : .16\nprint : $a\ndone\n','16\n'),(noida('Alpha : Beta\nGamma\n'),'Alpha : Beta\nGamma\n')],'github.com/saka29/Noida-Interpreter')
