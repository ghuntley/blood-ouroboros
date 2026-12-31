def nushell(s):
    sep='#'
    while "'"+sep in s: sep+='#'
    return "let source = r"+sep+"'"+s+"'"+sep+"\nprint -n $source\n"
wrap={'nushell':nushell}
labels={'nushell':['Nushell','Independent Nushell pipeline subset / QuickJS']}
controls=[('let x = 6\nprint ($x * 7)\n','42\n'),("print ('  aBc  ' | str trim | str upcase)\n",'ABC\n'),("let x = [2 3 4 5] | math sum\nprint ($x + 3)\n",'17\n'),('print ([3 4 5] | length)\n','3\n'),(nushell("abc'##x\n\"$x"),"abc'##x\n\"$x")]
def register(reg):
    reg('nushell','qjs',['--std','--script','/tools/atlas08a.js'],controls,'github.com/nushell/nushell')
