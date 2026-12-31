def exampl(s):
    assert all(x not in s for x in (chr(92)+'n',chr(92)+'t',chr(92)+'0'))
    return s.replace(':','\\:').replace('*','\\*').replace('"','\\"').replace('\n','\\n')+'\n'
wrap={'exampl':exampl}
labels={'exampl':['EXAMPL','Scanning loop, fallback and escapes / Python WASI']}
samples=[('prefix\naa:ignored\nend','prefixend'),('start\\n\n"aa":"bb"\n*:fallback\n\\*end','start\n*end'),(exampl('a:b"c\nd*'),'a:b"c\nd*')]
bad=['a:b:c','"a":"b','x\na:b\ny\nc:d']
def register(reg):
    reg('exampl','python',['-B','/tools/comet51b/exampl.py'],samples,'esolangs.org/w/index.php?title=EXAMPL&oldid=79683')
