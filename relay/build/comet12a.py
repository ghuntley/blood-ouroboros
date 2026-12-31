import json
def linotte(s):
    assert s.endswith('\n')
    return 'principal :\ndébut\n'+''.join('affiche '+json.dumps(line,ensure_ascii=False)+'\n' for line in s[:-1].split('\n'))
wrap={'linotte':linotte}
labels={'linotte':['Linotte','Linotte typed routines subset / CPython WASI']}
def register(reg):
    reg('linotte','python',['-B','/tools/comet12a/main.py'],[
        ('BonjourLeMonde :\ndébut\naffiche "Bonjour le monde !"','Bonjour le monde !\n'),
        ('suite :\na est un nombre\ndébut\na vaut 2 * 4\naffiche fibo(a)\nfibo :\n* n est un nombre\ndébut\nsi n est < 2, retourne n\nretourne fibo(n-1) + fibo(n-2)','21\n'),
        ('test :\nx est un texte\ndébut\nx vaut "oui"\naffiche x\nva vers suite\naffiche "non"\nsuite :\ndébut\naffiche 6 * 7','oui\n42\n')
    ],'github.com/cpc6128/LangageLinotte/tree/v3.14')
