import re
def encode(s):
 assert s.isascii()
 quoted=[]
 for i,t in enumerate(re.split(r"(['\n\r\t]|\\(?=[nt]))",s)):
  if not t:continue
  quoted.append('$%02X$'%ord(t) if i%2 else '"'+t.replace('"','""')+'"')
 return 'buf! = new StringBuilder(' + ('+'.join(quoted) or '""') + ')\nPRINT buf!.toString(),\n'
wrap={'bbj':encode}
labels={'bbj':['BBj','BBj string expressions and Java StringBuilder bindings / CPython WASI']}
def register(reg):
 reg('bbj','python',['-B','/tools/pulse02c/bbj.py'],[
 ('a! = new StringBuilder("red")\na!.append(" fox")\nPRINT a!.reverse().toString(),\n','xof der'),
 ('t$ = "cat"+$0a$\nPRINT t$,"dog"\n','cat\ndog\n'),
 ('b! = new StringBuilder("sun")\nc! = b!\nc!.append("shine")\nPRINT b!.toString(),\n','sunshine'),
 (encode("x'\"\\nt\n"),"x'\"\\nt\n")],'https://documentation.basis.cloud/BASISHelp/WebHelp/bbjobjects/BBjPrompt/BBjPrompt.htm')
