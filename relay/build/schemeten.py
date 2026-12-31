def osabie(s):
 assert 'ÿ' not in s
 return '34ç?'.join('"'+part+'"?' for part in s.split('"'))
wrap={'osabie':osabie}
labels={'osabie':['05AB1E','Local Scheme / BiwaScheme']}
def register(reg):
 reg('osabie','qjs',['--std','--script','/tools/schemeten/osabie.js'],[
 ('6 7*','42\n'),('6D+','12\n'),('"foo"R"bar"«?','oofbar'),('65ç?66ç,','AB\n')],
 'github.com/Adriandmen/05AB1E')
