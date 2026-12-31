def klambda(s):
 parts = s.split('"')
 assert len(parts)<24
 expr = '"'+parts.pop()+'"'
 while parts:
  expr = '(cn "'+parts.pop()+'" (cn (n->string 34) '+expr+'))'
 return '(rb-send (rb-const "STDOUT") write '+expr+')\n'
wrap={'klambda':klambda}
labels={'klambda':['Kλ (Klam)','gregspurrier/klam']}
def register(reg):
 reg('klambda','ruby',['--disable-gems','/tools/rubyrl/main.rb'],[('(rb-send (rb-const "STDOUT") puts (* 6 7))\n','42\n'),('(write-byte (+ 60 5) (rb-const "STDOUT"))\n','A'),(klambda('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/gregspurrier/klam')
