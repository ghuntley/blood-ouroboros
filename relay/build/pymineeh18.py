def eryx(s):
    assert s.endswith('\n') and '~EryQ~' not in s
    body=s[:-1].replace('"','~EryQ~')
    return 'import "string"\nlet a = str([""]); let q = a[2];\nprint(string.replace("' + body + '", "~EryQ~", q))\n'

wrap = {'eryx':eryx}
labels = {'eryx':['Eryx','ImShyMike/Eryx']}
files = {'eryx':'erun'}
samples = {'eryx':[('let x = 7;\nprint(x*6)','42\n'),('print(len("abc"))','3\n')]}
def register(reg):
    for id, (label, repo) in labels.items():
        reg(id, 'python', ['-B','/tools/pymineeh18/'+files[id]+'.py'], samples[id], 'github.com/'+repo)
