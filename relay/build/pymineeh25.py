from json import dumps
def hivar(s):
    assert s.endswith('\n')
    return 'program relay; main() {write(' + dumps(s,ensure_ascii=False).replace(r'\\x',r'\x') + ');};\n'
wrap={'hivar':hivar}
labels={'hivar':['Hivar','MarianoAlipi/hivar']}
files={'hivar':'hivarrun'}
samples={'hivar':[('program p; hivar int: n; byevar main() {n=6*7;write(n);};','42'),('program q; hivar int: n; byevar main() {n=5;n=n+3;write(n);};','8')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh25/'+files[id]+'.py'],samples[id],'github.com/'+repo)
