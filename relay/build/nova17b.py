import re
def encode(s):
    assert s.isascii()
    entries=[]
    for token in re.findall(r'[ -~]+|[\s\S]',s):
        if token[0]<' ' or token[0]=='\x7f':entries.append('CHR$('+str(ord(token))+')')
        else:entries.append('"'+token.replace('"','""')+'"')
    return 'PROC main:\nPRINT '+';'.join(entries)+';\nENDP\n'
wrap={'oplpsion':encode}
labels={'oplpsion':['Open Programming Language','Psion OPL console procedure subset / CPython WASI']}
controls=[
('PROC test:\nLOCAL i%,s&\ni%=1\nWHILE i%<=6\ns&=s&+i%\ni%=i%+1\nENDWH\nPRINT s&*2\nENDP','42\n'),
('CONST limit%=10\nPROC test:\nIF limit%>9\n PRINT "yes";\nELSE\n PRINT "no"\nENDIF\nENDP','yes'),
('proc main:\nlocal name$(8)\nname$="ABC"\nprint name$;len(name$);chr$(33)\nendp','ABC3!\n'),
('PROC run:\nPRINT "hello ""world"""\nENDP','hello "world"\n'),
(encode('A "quote"\n\t;!'),'A "quote"\n\t;!')]
bad=['PROC main:\nPRINT bogus%\nENDP','PROC test:\nPRINT "bad\nENDP','PROC test:\nIF 1\nPRINT 1\nENDP']
def register(reg):
    reg('oplpsion','python',['-B','/tools/nova17b/opl.py'],controls,'github.com/inseven/opolua/tree/9f90a62d768d3b7df0c6f1dd534ab830d49562f0')
