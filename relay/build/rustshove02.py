def shove(s):
    assert not any(c in s for c in ['"',"'","\n"])
    return "'"+s+"'S"
def emmental_line(s):
    from rustemmental import emmental
    return emmental(s).removesuffix('\n')
wrap={'shove':shove}
labels={'shove':['Shove','Ouroboros Rust (Shove, TIO behavior)']}
def register(reg):
    reg('shove','rustshove02',[],[
        ("'abc'SS","abcabc"),
        ("'xy''S')","xy"),
        ("'left'Sv\n       >'right'S","leftright"),
        ("'A'!S","A"),
    ],'github.com/TryItOnline/shove/tree/cf006b59b60a36926b9d839562ea68ecfa272216')
