def genzpy(s):
    assert s.endswith('\n') and "'" not in s
    return "bro print '"+s[:-1]+"'\n"
wrap={'genzpy':genzpy}
labels={'genzpy':['GenZPy','naurjhanvi/genZPy']}
files={'genzpy':'gz'}
samples={'genzpy':[('bro print 6 * 7','42.0\n'),("vibe check s = 'abc'\nbro print s",'abc\n')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh35/'+files[id]+'.py'],samples[id],'github.com/'+repo)
