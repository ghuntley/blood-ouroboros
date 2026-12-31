def resource(s):
    assert all(32<=ord(c)<127 for c in s)
    return '__INSERT_TABLE__'.join(x.translate({ord(c):'\\'+c for c in '\\~><+-*/%:Q.@=()EZ#?$'}) for x in s.split('__INSERT_TABLE__'))+'~'
wrap={'resource':resource}
labels={'resource':['Resource','A / independent queue interpreter']}
negative={'resource':'x+'}
def register(reg):
    reg('resource','python',['-B','/tools/spire48607a/main.py'],[
      ('abcd','dcba'),('ab>','ab'),('AB+','131'),('AA:=','1'),
      ('abc~','abc'),(resource('a:b\\c~1'),'a:b\\c~1')
    ],'esolangs.org/w/index.php?title=Resource&oldid=191815')
