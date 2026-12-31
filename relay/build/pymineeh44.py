D='__INSERT_TABLE__'
class Source(str):pass
def encode(text):
    return ''.join(f'PUSH {ord(c)}\nPRTCHR 0\n' for c in text)
def eco(s):
    code=Source(D.join(map(encode,s.split(D))))
    code.target=s
    return code
def nurture_eco(code):
    text=code.target
    assert text.isascii()
    def field(part):
        return "b''.fromhex('"+part.encode().hex()+"').decode()"
    source=("+'"+D+"'+").join(field(part) for part in text.split(D))
    table=','.join(str(k)+":'PUSH_"+str(k)+":PRTCHR_0:'" for k in sorted(set(text.encode()+b'0123456789Xabcdef')))
    return "write(("+source+").translate({"+table+"}).replace('_',"+field(' ')+").replace(':',"+field('\n')+").rstrip())\n"
wrap={'eco':eco}
labels={'eco':['Eco','Notxnorand73/Eco']}
files={'eco':'run'}
samples={'eco':[('PUSH 6\nPUSH 7\nMUL 0\nPRTINT 0\n','42'),('PUSH 65\nDUP 0\nPRTCHR 0\nPRTCHR 0\n','AA')]}
def register(reg):
    reg('eco','python',['-B','/tools/pymineeh44/run.py'],samples['eco'],'github.com/Notxnorand73/Eco')
