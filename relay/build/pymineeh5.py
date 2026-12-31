def hlanguage(s):
    assert s.endswith('\n')
    return 'print("' + s[:-1].replace('"', '''" + '"' + "''') + '")\n'
wrap = {'hlanguage': hlanguage}
labels = {'hlanguage': ['H Language','En-Hussain/h']}
samples = {'hlanguage': [('print(6 * 7)','42.0\n'), ('print("water" + "melon")','watermelon\n')]}
files = {'hlanguage':'h5run'}
def register(reg):
    for id, (label, repo) in labels.items():
        reg(id, 'python', ['-B','/tools/pymineeh5/'+files[id]+'.py'], samples[id], 'github.com/'+repo)
def ezscript(s):
    assert s.endswith('\n') and '"' not in s
    return 'print("' + s[:-1] + '")\n'
wrap.update(ezscript=ezscript)
labels.update(ezscript=['EZScript','FinTheDev/ezscript'])
samples.update(ezscript=[('print(6 * 7)','42\n'), ('print(50 - 14)','36\n')])
files.update(ezscript='e5run')
def fireflypy(s):
    import re
    assert s.endswith('\n') and not re.search(r'<[^>]+>',s)
    body = s[:-1].replace('\\','\\\\').replace("'",r"\x27").replace('"',r'\x22').replace('=',r'\x3d').replace('\n',r'\x0a')
    return "str text = '"+body+"'\nout <text>\n"
wrap.update(fireflypy=fireflypy)
labels.update(fireflypy=['Firefly (MatHeyyy)','MatHeyyy/Firefly'])
samples.update(fireflypy=[('num x = 6\nx += 36\nout <x>','42\n'),('str x = \'hey\'\nout <x>!','hey!\n')])
files.update(fireflypy='ff5run')
