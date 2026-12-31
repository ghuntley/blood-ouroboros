from goteaml import line
def talang(s):
 t=line(s)
 assert not t.endswith(chr(92))
 return 'concat "'+t.replace('"', chr(92)+'"')+'" ""\n'
wrap={'talang':talang}
labels={'talang':['Talang','talon-one/talang']}
def register(reg):
 reg('talang','goteamgrtalang',[],[('(* 6 7)','42\n'),('(contains "abc" "ab")','true\n'),(talang('a"b\nc\n'),'a"b\nc\n')],'github.com/talon-one/talang')
