from json import dumps
def ssharp(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'when (example). display '+dumps(s,ensure_ascii=False)+'.\n'
wrap={'ssharp':ssharp}
labels={'ssharp':['S#','neo-zero23/S-Sharp']}
def register(reg):
 reg('ssharp',"teamrustfk",[],[('when (example). display 6*7.', '42\n'), ('when (example). display "Hi".', 'Hi\n'), ('when (example). display "a\\nb".', 'a\nb\n')],'github.com/neo-zero23/S-Sharp')
