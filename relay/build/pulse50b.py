import json
def encode(s):
 return 'noprint '+json.dumps(s)+'\nprint that\n'
wrap={'referlines':encode}
labels={'referlines':['Refer','Relative line references and identity functions / CPython WASI']}
negative='print this'
tests=[('noprint "hello"\nprint that\nprintl that','hellohello\n'),('print the one 2 lines later\n# note\nnoprint "later"','later'),('(a:a)\nthat "hi"','hi'),(encode('a"b\n'),'a"b\n')]
def register(reg):
 reg('referlines','python',['-B','/tools/pulse50b/refer.py'],tests,'esolangs.org/w/index.php?title=Refer&oldid=125874')
