from json import dumps
def program(s):
    return 'module relay:\n\nimports:\n  module io\n  module stack\n\nmain: '+s+'\n'
def popr(s):return program(dumps(s,ensure_ascii=False)+' write_std')
labels={'popr':['popr','Independent Popr concatenative words and IO subset / CPython WASI']}
wrap={'popr':popr}
controls=[
(program('6 7 * ->str write_std'),'42'),
(program('"A" "B" swap ++ write_std'),'BA'),
(program('" 21 " strtrim <-str twice ->str write_std')+'\ntwice: dup +\n','42'),
(program('10 3 - ->str write_std "x" write_std'),'7x'),
(popr('A\\B\n"C"'),'A\\B\n"C"')]
def register(reg):
    reg('popr','python',['-B','/tools/comet04a/main.py'],controls,'github.com/HackerFoo/poprc/tree/6f3358c71c2c65431a7fb83b5e32bc3982dda058')
