def program(body):
 return "<x:modifications version='1.0' xmlns:x='http://www.xmldb.org/xupdate'>"+body+"</x:modifications>\n"
def append(body):return "<x:append select='/document'>"+body+"</x:append>"
def emit(s):
 txt=s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('\r','&#13;')
 return program(append('<x:text>'+txt+'</x:text>'))
wrap={'xupdate':emit}
labels={'xupdate':['Xupdate','XUpdate 1.0 document transformations / CPython WASI']}
bad=[b'<not-xml',b'<abc/>',program("<x:bad/>").encode()]
def register(reg):
 reg('xupdate','python',['-B','/tools/pulse00d/xupdate.py'],[
 (program(append('<a>A</a><a>B</a>')+"<x:update select='/document/a[2]'>C</x:update>"),'AC'),
 (program(append('<a>keep</a><b>discard</b>')+"<x:remove select='/document/b'/>"),'keep'),
 (program(append('<a>one</a>')+"<x:rename select='/document/a'>b</x:rename><x:insert-before select='/document/b'><c>zero</c></x:insert-before>"),'zeroone'),
 (program(append("<x:element name='a'><x:text>42</x:text></x:element>")+"<x:if test='/document/a'>"+append('<x:text>!</x:text>')+"</x:if>"),'42!'),
 (emit("a < b & >\n"),"a < b & >\n")],'xmldb-org.sourceforge.net/xupdate/xupdate-wd.html')
