import re
def starfish(s):
 def atom(m):
  c=m.group()
  if c=='\n':return 'a'
  if c=="'":return 'f2*9+'
  if c=='"':return 'f2*4+'
  return '"'+c+'"'
 assert s.isascii()
 return 'a0.l?!;o20.u;O'+re.sub(r"""[^'"\n]+|['"\n]""",atom,s)+'r20.\n'
wrap={'starfish':starfish}
labels={'starfish':['*><> (Starfish)','TheDiscordian/rust-starfish']}
def register(reg):
 reg('starfish','rustqtx',[],[('6u;O7*n;','42'),('2u123O8+n;','10'),(starfish("a'b\n"),"a'b\n")],'github.com/TheDiscordian/rust-starfish')

def starfish_single(s):
 return starfish(s).replace('"',"'")
