from json import dumps
def hangzhou(s):
    assert s.endswith('\n')
    return '话说 '+dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'hangzhou':hangzhou}
labels={'hangzhou':['HangzhouLang','xuemian168/hangzhou-lang']}
files={'hangzhou':'run'}
samples={'hangzhou':[('话说 6 * 7','42\n'),('老倌 abc 装 17\n话说 abc','17\n')]}
def register(reg):
    reg('hangzhou','python',['-B','/tools/pymineeh39/run.py'],samples['hangzhou'],'github.com/xuemian168/hangzhou-lang')
