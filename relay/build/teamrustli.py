from json import dumps
def universal(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'WHEN 1 > 0\nprint '+dumps(s,ensure_ascii=False)+'\nEND\n'
wrap={'universal':universal}
labels={'universal':['Universal','Mulaudzi1/UNIVERSAL']}
def register(reg):
 reg('universal',"teamrustli",[],[('total = 6\nWHEN total > 3\nprint total * 7\nEND', '42\n'), ('WHEN 1 > 0\nprint "Hi"\nEND', 'Hi\n'), ('WHEN 1 > 0\nprint "a\\nb"\nEND', 'a\nb\n')],'github.com/Mulaudzi1/UNIVERSAL')
