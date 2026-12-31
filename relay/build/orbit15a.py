def th1(s):
    table={i:f'\\x{i:02x}' for i in (*range(33),*map(ord,'$[]{}"\\;#'),127)}
    return 'set payload '+(s.translate(table) or '{}')+'\n'
wrap={'th1':th1}
labels={'th1':['TH1','Fossil TH1 core / WASI SDK 35']}
def register(reg):
    reg('th1','orbit15a',[],[
        ('set x 6; expr {$x * 7}','42'),
        ('proc inc {n} {return [expr {$n+1}]}; inc 41','42'),
        ('set n 0; foreach v {1 2 3 4} {set n [expr {$n+$v}]}; set n','10'),
        (th1('say "Hi" $v \\ [abc]\n'), 'say "Hi" $v \\ [abc]\n')
    ],'github.com/drhsqlite/fossil-mirror/tree/038dc61230572fb9b0d4d9fdbf2aff9ceed11bc4/src')
