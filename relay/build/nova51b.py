import shlex
def violet(s):
    assert s.endswith('\n') and '\r' not in s
    return 'PROGRAM START\n'+''.join('PRINTLINES '+shlex.quote(line)+'\n' for line in s[:-1].split('\n'))+'PROGRAM STOP\n'
wrap={'violet':violet}
labels={'violet':['VIOLET','VIOLET terminal language subset / Python WASI']}
samples=[('PROGRAM START\nSET #X 6\nMULT #X 7\nPRINT &LAST\nPROGRAM STOP\n',' 42\n'),('PROGRAM START\nSET #X 3\nWHILE GREATER #X 0\nPRINT #X\nSUB #X 1\nSET #X &LAST\nWHEND\nPROGRAM STOP\n',' 3\n 2\n 1\n'),('PROGRAM START\nIF LESSER 2 3\nIFY PRINTLINES yes\nIFN PRINTLINES no\nPROGRAM STOP\n','yes\n'),(violet('a"\\b\nx\'y\n'),'a"\\b\nx\'y\n')]
bad=['PRINTLINES xyz','PROGRAM START\nWHILE GREATER 1 0\nPROGRAM STOP','PROGRAM START\nSET #N abc\nPROGRAM STOP']
def register(reg):
    reg('violet','python',['-B','/tools/nova51b/violet.py'],samples,'github.com/jarcane/BlueBox/blob/9928d6ada1410e66ee71487612c6f536677c87f0/runviolet.py')
