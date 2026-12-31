from goteaml import line
def ok(s):
 t=line(s)
 assert '"' not in t
 return 'puts("'+t+'");\n'
def slope(s):
 t=line(s)
 pairs=[('zSlope34z',34),('zSlope96z',96),('zSlope92z',92)]
 for k,v in pairs:
  assert k not in t
  t=t.replace(chr(v),k)
 expr=chr(96)+t+chr(96)
 for k,v in pairs:
  expr='(string-replace '+expr+' `'+k+'` (rune->string '+str(v)+'))'
 return '(display-lines '+expr+')\n'
wrap={'ok':ok,'slope':slope}
labels={'ok':['OK','jesseduffield/OK'],'slope':['Slope','slope-lang/slope']}
def register(reg):
 reg('ok','worldgoaok',[],[('puts(6 * 7);\n','42\n'),('puts(NO!);\n','NO!\n'),(ok('abc\n'),'abc\n')],'github.com/jesseduffield/OK')
 reg('slope','worldgoaslope',[],[('(display-lines (* 6 7))\n','42\n'),(slope('a"b`c\\d\n'),'a"b`c\\d\n')],'git.rawtext.club/slope-lang/slope')
