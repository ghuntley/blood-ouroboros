def bidiroop(s):
    assert '\r' not in s
    return 'Function main\n  Print "'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"\n'
wrap={'bidiroop':bidiroop}
labels={'bidiroop':['Bidiroop','BoundedBeans function and scalar interpreter / CPython WASI']}
def register(reg):
 reg('bidiroop','python',['-B','/tools/orbit20b/bidiroop.py'],[
 ('Function main\n  Set n, 3\n  While n\n    Print n\n    Set n, n - 1','321'),
 ('Function f, Integer n\n  Return n * 7\nFunction f, String n\n  Return n -^ 0\nFunction main\n  Print <F>[f][6]\n  Print <F>[f]["hi"]','422'),
 ('Function main\n  Print ("abc" -/ 2) +* ("xyz" /- 1)','abyz'),
 ('Function main\n  If 1 /& 1\n    Print 42\n  Else\n    Print 7','7'),
 (bidiroop('test"hi"\\\na'),'test"hi"\\\na')
 ],'esolangs.org/w/index.php?title=Bidiroop&oldid=128361')
