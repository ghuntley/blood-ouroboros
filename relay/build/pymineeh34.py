from json import dumps
def frostka(s):
    assert s.endswith('\n')
    return 'put '+dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'frostka':frostka}
labels={'frostka':['frost (Keith Adler)','keithadler/frost']}
files={'frostka':'fr'}
samples={'frostka':[('put 6 * 7','42\n'),('put 9 into page count\nput page count + 1','10\n')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh34/'+files[id]+'.py'],samples[id],'github.com/'+repo)
