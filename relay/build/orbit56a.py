def firstgo(s):
    assert s.endswith('\n') and '_' not in s.replace('__INSERT_TABLE__','')
    return ''.join("output '"+line.replace(' ','_')+'\n' for line in s[:-1].split('\n'))+'end\n'
wrap={'firstgo':firstgo}
labels={'firstgo':['First.go','Zero / right-to-left string and program stacks, Python WASI']}
def register(reg):
    reg('firstgo','python',['-B','/tools/orbit56a/run.py'],[
        ('set foo |||\noutput cons get foo foo_is\n','foo is |||\n'),
        ('def twice append_dup\noutput twice cat\n','catcat\n'),
        ('output choice equals A A yes no\noutput choice 0 bad good\n','yes\ngood\n'),
        ('output replaceall banana a o\n','bonono\n'),
        (firstgo("hey 'there'!\n\n"),"hey 'there'!\n\n")
    ],'github.com/ThinkbotsAreFree/first.go/tree/0a391ec96905c9dd84b8e9a3acc46162c7f7847f')
