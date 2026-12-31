import re
def encode(s):
 assert s.isascii()
 pieces=[('Chr('+str(ord(part))+')' if ord(part[0]) < 32 or part[0]=='"' else '"'+part+'"') for part in re.findall(r'[^"\x00-\x1F]+|.',s,re.S)]
 return 'StdOut.Write('+(' + '.join(pieces) or '""')+')\n'
wrap={'xojo':encode}
labels={'xojo':['Xojo','ConsoleApplication.Run event subset / Python WASI']}
controls=[
 ('Var n As Integer = 6\nn = n * 7\nStdOut.Write(n.ToString)\n','42'),
 ('Var s As String = "  apple "\nStdOut.WriteLine(s.Trim.Uppercase)\n','APPLE\n'),
 ('For i As Integer = 65 To 69 Step 2\n  StdOut.Write(Chr(i))\nNext\n','ACE'),
 ('Var total As Integer = 0\nFor n As Integer = 1 To 4\n  total = total + n\nNext\nIf total = 10 Then\n  StdOut.WriteLine("ok")\nElse\n  StdOut.Write("bad")\nEnd If\n','ok\n'),
 (encode('q"\\x$\nHi\t!'),'q"\\x$\nHi\t!')]
def register(reg):
 reg('xojo','python',['-B','/tools/nova05a/xojo.py'],controls,'documentation.xojo.com/api/console/consoleapplication.html')
