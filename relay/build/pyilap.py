def imperator(s):
 assert s.endswith('\n') and '>' not in s and all(not l.startswith('<') and not l.endswith('<') for l in s[:-1].split('\n'))
 return ''.join('<'+l+'> P\n' for l in s[:-1].split('\n'))
wrap={'imperator':imperator}
labels={'imperator':['Imperator','Jaip-Coding/Imperator']}
def register(reg):
 reg('imperator','python',['-B','/tools/pyilap/run.py'],[('V msg = <hello>\n<say > + msg P\n','say hello\n'),(imperator('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/Jaip-Coding/Imperator')
