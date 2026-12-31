def source(s):
    assert s.endswith('\n') and ' TO ' not in s and '\r' not in s
    return ''.join('FROM "'+t+'" TO OUT\n' for t in s[:-1].split('\n'))
wrap={'fromhereto':source}
labels={'fromhereto':['FROM HERE TO THERE','PythonshellDebugwindow / Python WASI']}
reject=('FROM 1 TO x ++ 2','invalid destination')
def register(reg):
 reg('fromhereto','python',['-B','/tools/nova11b/main.py'],[
 ('FROM 19 TO n\nFROM n TO n - 1\nFROM n TO n * 4\nFROM n TO OUT','5\n'),
 ('FROM 3 TO LINE\nFROM 8 TO OUT\nFROM 7 TO OUT\nFROM LINE TO OUT','3\n'),
 ('FROM 0 TO a; FROM 0 TO b; FROM 0 TO 42; FROM a TO OUT; FROM b TO OUT','42\n42\n'),
 (source('Hello\nWorld\n'),'Hello\nWorld\n')],'esolangs.org/w/index.php?title=FROM_HERE_TO_THERE&oldid=96881')
