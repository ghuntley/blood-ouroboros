import json
def lmao(s):
    assert s.endswith('\n')
    return json.dumps(s,ensure_ascii=False)+' print\n'
wrap={'lmao':lmao}
labels={'lmao':['Lmao','KesseNones/LmaoProgrammingLanguage 0.40.0']}
def register(reg):
    reg('lmao','teamrustlmao',[],[
        ('6 7 * "String" cast printLine\n','42\n'),
        ('"Hello " "世界" ++ printLine\n','Hello 世界\n'),
        (lmao('alpha "β"\na\\b\n'),'alpha "β"\na\\b\n')],'github.com/KesseNones/LmaoProgrammingLanguage')
