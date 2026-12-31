def gocat(s):
    assert s.endswith('\n') and '"' not in s
    return ''.join('catsays: "' + line + '"\n' for line in s[:-1].split('\n'))
wrap={'gocat':gocat}
labels={'gocat':['goCAT','iori95gdl-pixel/goCAT']}
files={'gocat':'run'}
samples={'gocat':[('new cat sam "Ada"\ncatsays: sam','Ada\n'),('catfood: comment\ncatsays: "one"\ncatsays: "two"','one\ntwo\n')]}
def register(reg):
    reg('gocat','python',['-B','/tools/pymineeh38/run.py'],samples['gocat'],'github.com/iori95gdl-pixel/goCAT')
from teamrustnx import Source

def gocat_garrote(s):
    x=Source(gocat(s))
    x.target=getattr(s,"target",None)
    return x

def mommy_gocat(s):
    from teamjsgs import mommyscript
    return mommyscript(s).replace('whisper(data);',r'whisper("catsays: \x22"+data+"\x22");')
wrap['gocat']=gocat_garrote
