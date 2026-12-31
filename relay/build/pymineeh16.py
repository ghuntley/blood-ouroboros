def flowfeel(s):
    assert s.endswith('\n')
    body=s[:-1].replace('\\','\\\\').replace('"',r'\x22').replace("'",r'\x27').replace('\n',r'\n')
    return "Set payload to '" + body + "'\nShow payload\n"

def hole2(s):
    assert s.endswith('\n') and '"' not in s
    return ''.join('print "' + line + '"\n' for line in s[:-1].split('\n'))

wrap = {'flowfeel':flowfeel, 'hole2':hole2}
labels = {'flowfeel':['Flow (Feelia)','feelia-it/flow'], 'hole2':['Hole-V2','sjusjdkzhsiqjqbz-rgb/Hole-V2']}
files = {'flowfeel':'flowrun', 'hole2':'holerun'}
samples = {
    'flowfeel':[('Set v to 6 * 7\nShow v\n','42\n'),('Set x to 9\nSet y to x + 1\nShow y\n','10\n')],
    'hole2':[('print 6 * 7\n','42\n'),('print 10 + 13\n','23\n')],
}
def register(reg):
    for id, (label, repo) in labels.items():
        reg(id, 'python', ['-B','/tools/pymineeh16/'+files[id]+'.py'], samples[id], 'github.com/'+repo)
