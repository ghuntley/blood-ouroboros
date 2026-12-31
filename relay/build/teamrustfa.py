def stringed(s):
 assert s.isascii()
 return '"'+s.replace('\\','\\\\').replace('"','\\"')+'"\n'
wrap={'stringed':stringed}
labels={'stringed':['Stringed','neverRare/stringed-old']}
def register(reg):
 reg('stringed','teamrustfa',[],[('"4"+"2"','42'),('"ABC"["1":"2"]','B'),('"a\\"b"','a"b')],'github.com/neverRare/stringed-old')
