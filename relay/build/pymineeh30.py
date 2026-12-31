def fourward(s):
    assert s.endswith('\n') and '"' not in s
    return 'print("' + s[:-1] + '");\n'
wrap={'fourward':fourward}
labels={'fourward':['FourwardLang','ompatel215/FourwardLang']}
files={'fourward':'frun'}
samples={'fourward':[('let x = 7; print(x * 6);','42\n'),('let k = 4; if (k > 3) { print("big"); }','big\n')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh30/'+files[id]+'.py'],samples[id],'github.com/'+repo)
