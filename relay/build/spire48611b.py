def source(s):
    assert '\n' not in s
    return 'Output "'+s+'"\n'
wrap={'output11':source}
labels={'output11':['Output','Input, source and literal command semantics / Python WASI']}
reject=('Output 1','invalid output')
def register(reg):
    reg('output11','python',['-B','/tools/spire48611b/main.py'],[
      ('Input\nOutput the input\nOutput "!"\n!\nhello','hello!'),
      ("Output the program's source code","Output the program's source code"),
      ('Output the input\nOutput "A"\noutput "B"\nOutput "C"','AC')],'esolangs.org/w/index.php?title=Output&oldid=121723')
