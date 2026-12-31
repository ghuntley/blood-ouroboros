from json import dumps
def naijascript(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'shout('+dumps(s,ensure_ascii=False)+')\n'
wrap={'naijascript':naijascript}
labels={'naijascript':['NaijaScript','xosnrdev/naijascript']}
def register(reg):
 reg('naijascript',"teamrustkk",[],[('make n get 6\nif to say (n pass 5) start\n    shout(n times 7)\nend', '42\n'), ('shout("Hi")', 'Hi\n'), ('shout("a\\nb")', 'a\nb\n')],'github.com/xosnrdev/naijascript')
