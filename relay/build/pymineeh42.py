def enlist(s):
    assert s.endswith('\n')
    text=s[:-1].encode('unicode_escape').decode().replace('"',r'\x22')
    return '“'+text+'”\n'
wrap={'enlist':enlist}
labels={'enlist':['Enlist','alexander-liao/enlist']}
files={'enlist':'run'}
samples={'enlist':[('6×7\n','42\n'),('“hello”\n','hello\n'),('40+2\n','42\n')]}
def register(reg):
    reg('enlist','python',['-B','/tools/pymineeh42/run.py'],samples['enlist'],'github.com/alexander-liao/enlist')
