def letterbox(s):
 assert "'" not in s
 return "P'"+s+"'"+chr(10)
wrap={'letterbox':letterbox}
labels={'letterbox':['Letterbox','letterbox-lang 0.3.4']}
def register(reg):
 reg('letterbox','teamrustaf',['letterbox'],[('Sa4 Cab Pb','4'),("P'Hello world'","Hello world")],'github.com/CNatcharian/letterbox-lang')
def indo(s):
 return 'cetak(\''+s.replace('\\','\\\\').replace("'", """');cetak("'");cetak('""")+"');\n"
wrap['indo']=indo
