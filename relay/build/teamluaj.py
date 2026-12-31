import re
def noops(s):
 assert s.endswith('\n')
 return 'print '+re.sub(r"""[\\\s"'()]""",lambda m:'\\%03d'%ord(m[0]) if ord(m[0])<=127 else m[0],s[:-1])+'\n'
def luisp(s):
 assert s.endswith('\n')
 parts=re.split(r"""([^()'"\s]+)""",s[:-1])
 t=''.join(x+' ' if i%2 else '"'+x.replace('"','\\"')+'"' for i,x in enumerate(parts) if x)
 return '(print (strconcat '+t+'))\n'
def tif(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'")\n'
wrap={'noops':noops,'luisp':luisp,'tif':tif}
labels={'noops':['Noops','jessefromearth/noops'],'luisp':['Luisp','TK-A369/luisp'],'tif':['tif','grassleaff/tif']}
def register(reg):
 reg('noops','lua',['/tools/teamluaj/noops.lua'],[
  ('var x is 6 mul 7\nprint x\n','42\n'),
  ('var y is 3 plus 4\nprint answer y\n','answer 7\n'),
  (noops('abc\n'),'abc\n')],'github.com/jessefromearth/noops')
 reg('luisp','lua',['/tools/teamluaj/luisp.lua'],[
  ('(print (* 6 7))\n','42\n'),
  ('(set x 7)(print (+ (x) 5))\n','12\n'),
  (luisp('a"b\\c\n'),'a"b\\c\n')],'github.com/TK-A369/luisp')
 reg('tif','lua',['/tools/teamluaj/tif.lua'],[
  ('let int:x = 6 print(x * 7)\n','42\n'),
  ('fn int:sum(a,b) { return a + b } print(sum(17,25))\n','42\n'),
  (tif('abc\n'),'abc\n')],'github.com/grassleaff/tif')
