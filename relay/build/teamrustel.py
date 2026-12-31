from json import dumps
def tilde(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'say '+dumps(s,ensure_ascii=False)+' \n'
wrap={'tilde':tilde}
labels={'tilde':['Tilde','tj-mc/tilde']}
def register(reg):
 reg('tilde',"teamrustel",[],[('say 6*7', '42\n'), ('say "Hi" ', 'Hi\n'), ('say "a\\nb" ', 'a\nb\n')],'github.com/tj-mc/tilde')
