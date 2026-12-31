"""Split the Uiua literal before quoting it, leaving the dynamic slot intact."""
from json import dumps
import teamrustba
def uiua(item):
    marker='__INSERT_TABLE__'
    head,tail=item.target.split(marker)
    chunks=lambda t:[t[i:i+8192] for i in range(0,len(t),8192)]
    args=chunks(head)+[marker]+chunks(tail)
    original=teamrustba.uiua(item)
    prefix,suffix=original.split(dumps(item.target),1)
    return prefix+'\njoin : '.join(map(dumps,args))+suffix
wrap={'uiua':uiua}
labels={}
def register(reg):pass
