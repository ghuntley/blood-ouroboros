from goteaml import line
def pipefish(s):
 t=line(s)
 assert '\r' not in t
 back=chr(96)
 q=back+t.replace(back,back+' + "'+back+'" + '+back).replace('\n',back+' + "\\n" + '+back)+back
 return 'cmd\n\nmain :\n    message = '+q+'\n    post message\n'
wrap={'pipefish':pipefish}
labels={'pipefish':['Pipefish','Original Pipefish command and function subset / WASI Python']}
def register(reg):
 reg('pipefish','python',['-B','/tools/atlas62a/pipe.py'],[
 ('def\n\ntwice(x int) : x * 2\n\ncmd\n\nmain :\n    post (20 + 1) -> twice\n','42\n'),
 ('cmd\n\nmain :\n    a = "ab" + "cd"\n    post len(a)\n    post a\n','4\nabcd\n'),
 ('cmd\n\nmain :\n    post 7 -> that * that\n','49\n'),
 (pipefish('a"b\\X\nC\n'),'a"b\\X\nC\n')],'github.com/tim-hardcastle/Pipefish/tree/bdbf93413275de58d2cf972d4f16b5286af9d7b4')
