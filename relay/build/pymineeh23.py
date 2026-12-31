from json import dumps
def esaad(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '"' not in s
    return 'Say "' + s[:-1] + '".\n'
def gravlang(s):
    assert s.endswith('\n') and r'\n' not in s and r'\t' not in s
    return 'print(' + dumps(s[:-1],ensure_ascii=False).replace(r'\\x', r'\x') + ');\n'
wrap={'esaad':esaad, 'gravlang':gravlang}
labels={'esaad':['E (Onlysaad00)','Onlysaad00/E'], 'gravlang':['GravLang','suryanshubisht7/GravLang']}
files={'esaad':'esaadrun','gravlang':'gravity'}
samples={
'esaad':[('Set n to 7. Say n plus 5.','12\n'),('Set n to 3. Change n to 9. Say n.','9\n')],
'gravlang':[('let n = 6; print(n * 7);','42\n'),('let s = "hello"; print(s + "!");','hello!\n')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh23/'+files[id]+'.py'],samples[id],'github.com/'+repo)
