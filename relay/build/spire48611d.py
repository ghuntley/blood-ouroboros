def source(s):
    assert s.endswith('\n')
    q=ascii(s[:-1])
    if q[0]=='"':q="'"+q[1:-1].replace("'","\\'")+"'"
    return 'c[print,('+q.replace('"',r'\x22')+',),{}](1)'
wrap={'onebuild11':source}
labels={'onebuild11':['Oneliner','Queued blocks and variable environments / Python WASI']}
reject=('c[unknown,(),{}](1)','unknown function')
def register(reg):
    reg('onebuild11','python',['-B','/tools/spire48611d/main.py'],[
      ('c()["x",42]()[print,(c["x"],),{}](1)','42\n'),
      ('c[print,("X",),{}].b()(1)','X\nX\n'),
      (source('X"Y\n'),'X"Y\n')],'esolangs.org/w/index.php?title=Oneliner&oldid=128547')
