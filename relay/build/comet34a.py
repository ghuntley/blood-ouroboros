def encode(s):
    return '"'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')+'"w[0>]{bct1-}$'
wrap={'subterra':encode}
labels={'subterra':['Subterra','Subterra integer stack and subroutine interpreter / CPython WASI']}
controls=[
('3 w[0>]{&p1-}$','321'),
('0{&*} 7 0#p 1[2+] 4 1#p','494'),
('3 5 <?{65c}:{66c} 2 4 * p','A8'),
('"abc" $@ccc','cba'),
(encode('a~b \\ " $\n'), 'a~b \\ " $\n')]
def register(reg):
 reg('subterra','python',['-B','/tools/comet34a/run.py'],controls,'github.com/tripl3dogdare/Subterra/tree/501ddde11891dbc7ef6ad698d6f1955274d95c90')
