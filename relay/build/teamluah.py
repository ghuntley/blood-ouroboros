def cmdscript(s):
 assert s.endswith('\n')
 lines=s[:-1].split('\n')
 assert all(x and x.lstrip()==x for x in lines)
 return ''.join('/say '+x+'\n' for x in lines)
wrap={'cmdscript':cmdscript}
labels={'cmdscript':['Command Script','devmanso/command-script']}
def register(reg):
 reg('cmdscript','lua',['/tools/teamluah/cmdscript.lua'],[
  ('/multiply\n6\n7\n','42\n'),
  ('/subtract\n59\n17\n/add\n1\n2\n','42\n3\n'),
  (cmdscript('abc\n'),'abc\n')],'github.com/devmanso/command-script')
