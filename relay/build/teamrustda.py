def module(s):
 return 'Attribute VB_Name = "Relay"\nSub Main()\n    Debug.Print '+s+'\nEnd Sub\n'
def vb6(s):
 assert s.endswith('\n')
 return module('"'+s[:-1].replace('"','""').replace('\n','" & vbLf & "')+'"')
wrap={'vb6':vb6}
labels={'vb6':['Visual Basic 6','vb6interpret']}
def register(reg):
 reg('vb6','teamrustda',[],[(module('6 * 7'),'42\n'),(module('"Hello"'),'Hello\n'),(module('"A" & vbLf & "B"'),'A\nB\n')],'github.com/scriptandcompile/vb6')
