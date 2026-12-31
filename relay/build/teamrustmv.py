def rant(s):
 return '"'+s.replace('"','""')+'"\n'
wrap={'rant':rant}
labels={'rant':['Rant','rant-lang/rant']}
def register(reg):
 reg('rant','teamrustmv',[],[('[$greet:name] {Hello <name>!} [greet:world]','Hello world!'),('"a""b"','a"b'),('"a\nb"','a\nb')],'github.com/rant-lang/rant')
