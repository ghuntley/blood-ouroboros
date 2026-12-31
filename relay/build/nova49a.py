import re
def senpai(s):
    assert s.endswith('\n')
    parts=[]
    for line in s[:-1].split('\n'):
        tokens=[]
        for chunk in re.split('('+r'\\*'+ '")',line):
            if not chunk:continue
            if chunk.endswith('"'):tokens.extend('['+str(ord(c))+']' for c in chunk)
            else:
                m=chunk.rstrip('\\')
                if m:tokens.append('"'+m+'"')
                tokens.extend(['[92]']*(len(chunk)-len(m)))
        expr=' and '.join(tokens) if tokens else '""'
        parts.append('Your message is very '+expr+'!\nShow me your message!\nShow me your love!\nNotice me, senpai!\n')
    return 'Senpai? Can I see your message?\n'+''.join(parts)
labels={'senpai':['Senpai','PySenpai b2d6bc66 / Python WASI']}
wrap={'senpai':senpai}
end='Show me your x!\nShow me your love!\nNotice me, senpai!\n'
start='Senpai? Can I see your x?\n'
controls=[
(start+'Your x is very 6 times 7!\n'+end,'42\n'),
(start+'Your x is very [65] and [66]!\n'+end,'AB\n'),
(start+'Your x is very 3!\nLet\'s keep this going as long as you likey x is greater than 0:\n'+end+'Your x is very x minus 1!\nWe can stop now!\n','3\n2\n1\n'),
(senpai('a"b\\n\nZ\n'),'a"b\\n\nZ\n')]
negative='Your missing is very 5!'
def register(reg):
    reg('senpai','python',['-B','/tools/nova49a/run.py'],controls,'github.com/4gboframram/PySenpai/tree/b2d6bc661c622d3e0f068963109a0ebbedb408e0')
