def goontouch(s):
    assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
    return 'print("'+s[:-1]+'");\n'
wrap={'goontouch':goontouch}
labels={'goontouch':['Goonlang (Touchcreator)','Touchcreator/goonlang']}
files={'goontouch':'gt'}
samples={'goontouch':[('print(35 + 7);','42\n'),('n = 9; print(n);','9\n')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh33/'+files[id]+'.py'],samples[id],'github.com/'+repo)

def ksm_more_markers(s):
    commands=[]
    for c in (34,39,92,96,10,13):
        if chr(c) in s:
            marker=next(x for x in '@#%|?^~;:+=<>!&,$.' if x not in s)
            s=s.replace(chr(c),marker)
            commands.append('push '+marker+'\npush '+str(c)+'\nchar\n')
    return '.ksm\n'+''.join(reversed(commands))+'push X'+s+'X\nsubstr 1 -1\n'+'replace\n'*len(commands)+'emit\n'
