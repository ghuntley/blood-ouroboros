def encode(s):
    assert '<@' not in s and '</@>' not in s and '|' not in s
    return '<@ SAYLIT>'+s+'</@>'
wrap={'peloton':encode}
labels={'peloton':['Peloton','Independent Peloton fixed-length English opcode interpreter / CPython WASI']}
def register(reg):
 reg('peloton','python',['-B','/tools/spire48603d/main.py'],[
 ('<@ SAYFCTLIT>6</@>','720'),
 ('<@ ITEFORLITLIT>3|<@ SAYPOSFOR>...</@></@>','123'),
 ('<@ SAYUPPLIT>Title</@>:<@ SAYLOWLIT>UP</@>','TITLE:up'),
 ('<@ ITEFORLITLIT>2|<@ SAYFCTLIT>4</@> </@>','24 24 ')],'rosettacode.org/wiki/Category:Peloton')
