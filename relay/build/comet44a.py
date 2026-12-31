from html import escape
def table(headers,rows):
    def row(tag,items):return '<tr>'+''.join('<'+tag+'>'+item+'</'+tag+'>' for item in items)+'</tr>'
    return '<table>'+row('th',headers)+''.join(row('td',r) for r in rows)+'</table>'
def command(name,**args):
    if not args:return table(['Command'],[[name]])
    return table(['Command','Parameters'],[[name,table(args,[[escape(x,quote=False).replace(chr(34),"&quot;").replace(chr(10),"&#10;") for x in args.values()]])]])
def program(*cmds):
    return table(['Line Number','Command(s)'],[[str(i),cmd] for i,cmd in enumerate(cmds,1)])
def emit(s):
    return program(command('Set Variable to Value',Variable='msg',Value=s),command('Print Variable',Variable='msg'))
wrap={'tablelang':emit}
labels={'tablelang':['TableLang','TableLang nested HTML table subset / CPython WASI']}
controls=[(program(command('Print Text',Text='Hello, world!')),'Hello, world!'),(program(command('Set Variable to Value',Variable='x',Value='5'),command('While',Variable='x',Expression='Equals 5'),command('Start Loop'),command('Print Variable',Variable='x'),command('Set Variable to Value',Variable='x',Value='4'),command('End Loop'),command('Print Variable',Variable='x')),'54'),(emit('x & y < >\n'),'x & y < >\n')]
def register(reg):
    reg('tablelang','python',['-B','/tools/comet44a/main.py'],controls,'esolangs.org/wiki/TableLang')
