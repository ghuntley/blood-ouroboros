from json import dumps

def etcore(s):
    assert s.endswith('\n')
    return 'emit(' + dumps(s[:-1], ensure_ascii=False) + ')\n'

wrap = {'etcore':etcore}
labels = {'etcore':['ET','carshoel/et-core']}
files = {'etcore':'etrun'}
samples = {'etcore':[('x = 7\nemit(x*6)\n','42\n'),('emit(6+8)\n','14\n')]}
def register(reg):
    for id, (label, repo) in labels.items():
        reg(id, 'python', ['-B','/tools/pymineeh19/'+files[id]+'.py'], samples[id], 'github.com/'+repo)
