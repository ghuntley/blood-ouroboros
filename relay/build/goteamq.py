from goteaml import line
def runtime_script(s):
 return "prt '"+line(s).replace(chr(92),chr(92)*2).replace("'","\\'").replace(chr(10),"\\n")+"'\n"
def homescript(s):
 assert s.endswith(" \n")
 q="'" if "'" not in s else '"'
 assert q not in s
 return "print("+q+s[:-2]+q+")\n"
def goo(s):
 assert "'" not in s
 return "(print '"+line(s)+"')\n"
wrap={'goo':goo,'runtime_script':runtime_script,'homescript':homescript}
rows=[
 ('goo','Goo','teriyake/goo',('(print (* 6 7))','42\n')),
 ('runtime_script','Runtime Script','yjlo123/runtime-go',('let x 6\nmul y $x 7\nprt $y','42\n')),
 ('homescript','Homescript','MikMuellerDev/homescript',('if 6<7 {print("42")}','42 \n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:
  t='abc \n' if n=='homescript' else 'abc\n'
  reg(n,'goteamq'+n,[],[a,(wrap[n](t),t)],'github.com/'+url)
