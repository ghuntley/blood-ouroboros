def gamma(s):
 assert s.isascii() and s.isprintable() and '|' not in s
 return '0X"'+s.replace('"','""')+'"XXSXrRE'
wrap={'gammasun47':gamma}
labels={'gammasun47':['Gammaplex','Eastward integer and text rendering subset / CPython WASI']}
negative='0X"abcRE'
def register(reg):
 reg('gammasun47','python',['-B','/tools/sun56047a/gamma.py'],[('6#7*iRE','42'),('33w+rRE','B'),('0X"ABC"XXrRE','CBA'),(gamma('say "Hi"'),'say "Hi"')],'esolangs.org/w/index.php?oldid=175449')
