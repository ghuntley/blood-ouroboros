def harrypotter(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '"' not in s
    return 'lumos "' + s[:-1] + '"\n'
wrap={'harrypotter':harrypotter}
labels={'harrypotter':['HarryPotter Language','as1mic/HarryPotter-Language']}
files={'harrypotter':'hprun'}
samples={'harrypotter':[('expelliarmus n = 7\nlumos n * 6\n','42\n'),('crucio a\nconfringo a 18\nlumos legilimens a 0\n','18\n')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh27/'+files[id]+'.py'],samples[id],'github.com/'+repo)
