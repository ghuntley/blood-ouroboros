import json
def eighth(s):
    return json.dumps(s,ensure_ascii=False)+' . bye\n'
wrap={'eighth':eighth}
labels={'eighth':['8th','Independent 8th stack and quotation subset / QuickJS']}
def register(reg):
    reg('eighth','qjs',['--std','--script','/tools/atlas13b.js'],[
        (": fact 1 swap ' n:* 1 rot loop ; 7 fact . cr bye\n",'5040\n'),
        (': sq dup n:* ; ( sq . cr ) 3 5 loop bye\n','9\n16\n25\n'),
        ('( ( 42 putc ) swap times cr ) 1 3 loop bye\n','*\n**\n***\n'),
        (": emit . ; ' emit 2 5 loop- bye\n",'5432'),
        (eighth('Hello "x"\\\nworld!'),'Hello "x"\\\nworld!')],'8th-dev.com/manual.html')
