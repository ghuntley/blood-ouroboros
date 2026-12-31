def sheer(s):
 assert s.endswith('\n') and '\r' not in s
 return ''.join('print "'+line.replace('"','""')+'"\n' for line in s[:-1].split('\n'))
wrap={'sheerpower4gl':sheer}
labels={'sheerpower4gl':['SheerPower4GL','Integer and string console subset / CPython WASI']}
def register(reg):
 reg('sheerpower4gl','python',['-B','/tools/nova00a/sheer.py'],[
 ("let x=7\nprint x; -10\nend\n"," 7 -10 \n"),
 ("for i=5 to 1 step -2\n s=s+i\nnext i\nprint str$(s)\n","9\n"),
 ("a$='don''t'\nprint ucase$(a$);chr$(33) // test","DON'T!\n"),
 ("for i=1 to 2\nif i=2 then\nprint 'even'\nelse\nprint 'odd'\nend if\nnext i","odd\neven\n"),
 (sheer('a"b\\c\n\n'), 'a"b\\c\n\n')],'www.ttinet.com/sheerpower_pdf.html')
