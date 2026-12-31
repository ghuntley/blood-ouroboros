def gotoart(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '[' not in s and not s.endswith((';\n',':\n'))
    return 'goto 2 + 5\nskipped\n7:\n' + s
wrap={'gotoart':gotoart}
labels={'gotoart':['Goto Language (arthexis)','arthexis/goto']}
files={'gotoart':'gtrun'}
samples={'gotoart':[('goto 7 * 6\nwrong\n42:\nright\n','right\n'),('goto 10 + 3\n','13\n')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh28/'+files[id]+'.py'],samples[id],'github.com/'+repo)
