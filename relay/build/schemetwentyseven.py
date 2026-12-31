def torth(s):
 assert s.isascii()
 t=s.replace('\\','\\\\').replace('"','\\"').replace('\r','\\r').replace('\n','\\n').replace('\t','\\t')
 return '"'+t+'"\n'
wrap={'torth':torth}
labels={'torth':['Torth','Local Scheme / BiwaScheme']}
def register(reg):
 reg('torth','qjs',['--std','--script','/tools/schemetwentyseven/torth.js'],[
 ('2 2 + .','11'),(': SQUARE DUP * ; 11 SQUARE .','121'),
 ('10 WHILE DUP . 1 - THEN DROP','1021'),
 ('0 IF "yes" ELSE "no" THEN .','no0'),
 ('1 2 10 REVERSE . . .','1210')],
 'esolangs.org/wiki/Torth')
