def encode(s):
    assert "'" not in s and '\n' not in s and '\r' not in s
    return "debug = '"+s+"'"
wrap={'glovepie':encode}
labels={'glovepie':['GlovePIE','Single-pass scalar evaluator with Debug capture / CPython WASI']}
tests=[
 ('var.x = 6\nvar.y = 7\ndebug = var.X * var.Y','42'),
 ("var.s = 'hello'\ndebug = var.s + ' world'","hello world"),
 ("if 3 > 2 then\n debug = 'A'\nelse\n debug = 'B'\nend if",'A'),
 ("var.n = 3\nvar.s = ''\nwhile var.n > 0 do\n var.s = var.s + var.n\n var.n = var.n - 1\nend while\ndebug = var.s",'321'),
 ("if 'X ' != 'x' then\n debug = 'bad'\nelse\n debug = 'ok'\nendif",'ok'),
 (encode('a"b #1'),'a"b #1')]
def register(reg):
    reg('glovepie','python',['-B','/tools/pulse28d/glovepie.py'],tests,'github.com/GlovePIEPreservation/GlovePIE/blob/master/GlovePIE-0.46/documentation.rtf')
bad=['debug = (1 + 2','if true then\ndebug = 42','debug = 1 / 0']
payload='a"2...::!!!!'
