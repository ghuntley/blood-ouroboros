def englishsharp(s):
    assert s.endswith('\n')
    table = {ord(c): '(' + str(ord(c)) + ')' for c in '"\n\r:[]('}
    if not s.isascii():
        table.update({ord(c): '(' + str(ord(c)) + ')' for c in set(s) if not c.isascii()})
    return 'this script uses: easyio\ndisplay "' + s[:-1].translate(table) + '"\n'

wrap = {'englishsharp': englishsharp}
labels = {'englishsharp':['English Sharp','hotdogdevourer/English-Sharp']}
files = {'englishsharp':'erun'}
samples = {'englishsharp': [
    ('this script uses: easyio\ndo the following 2 times\ndisplay "hi"\nend doing','hi\nhi\n'),
    ('this script uses: easyio\nthe text name is "Ada" and it should be string\ndisplay "Hi {name}"','Hi Ada\n'),
]}
def register(reg):
    for id, (label, repo) in labels.items():
        reg(id, 'python', ['-B','/tools/pymineeh10/'+files[id]+'.py'], samples[id], 'github.com/'+repo)
