import re
def emit(s):
    data=s.encode()
    items=re.findall(rb'[^;"\x00-\x1f\x7f-\xff]+|[;"\x00-\x1f\x7f-\xff]',data)
    parts=['"'+part.decode()+'"' if 32<=part[0]<127 and part[0] not in (34,59) else 'CHR('+str(part[0])+')' for part in items]
    return '0010 A$='+('+'.join(parts) or '""')+'\n0020 PRINT RECORD A$\n0030 END\n'
wrap={'bbx':emit}
labels={'bbx':['BBx','BASIS Business BASIC record and expression subset / CPython WASI']}
negative='0010 PRINT RECORD 42\n'
def register(reg):
    reg('bbx','python',['-B','/tools/pulse57c.py'],[
      ('0010 N=8*8\n0020 A$=CHR(N+1)+CHR(N+2)\n0030 PRINT RECORD A$\n','AB'),
      ('A$="Z"\nPRINT STR(ASC(A$)),"!",\n','90!'),
      (emit('hi; "Hello"\n'),'hi; "Hello"\n')],'documentation.basis.cloud/BASISHelp/WebHelp/commands/write_verb.htm')
