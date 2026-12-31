from json import dumps
def paste(s):
 return '(put '+dumps(s,ensure_ascii=False)+')\n'
wrap={'paste':paste}
labels={'paste':['Paste','slerpyyy/paste-lang']}
def register(reg):
 reg('paste',"teamrustfb",[],[('(put (* 6 7))', '42'), ('(put "Hi")', 'Hi'), ('(put "a\\nb")', 'a\nb')],'github.com/slerpyyy/paste-lang')
