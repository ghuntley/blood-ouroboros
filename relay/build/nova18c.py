import json
def emit(s):
    assert s.isascii()
    return 'COut '+json.dumps(s)+'\n'
wrap={'blackberry':emit}
labels={'blackberry':['Blackberry','Local Blackberry stack and console interpreter / CPython WASI']}
def register(reg):
    reg('blackberry','python',['-B','/tools/nova18c/run.py'],[
      ('Push 7 Push 9 Swap Pop a Pop b COut a COut b','79'),
      ('Push "hello" Dupe Pop a Push 1 Discard Pop b COut a COut b','hellohello'),
      ('Push 4 Pop i Push i Push 5 Purge COut i','4'),
      ('Push 3 Push 4 Pop x Pop x COut x','3'),
      (emit('COut "A"\n\\Z'),'COut "A"\n\\Z')],'esolangs.org/w/index.php?title=Blackberry&oldid=118045')
