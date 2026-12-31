def encode(s):
    assert s.isascii() and s.endswith('\n') and '\x60' not in s
    def escape(l):
        return l.replace('\\','\\b').replace('%','%%').replace('"','\\"').replace('\t','\\t')
    return ''.join('#write "'+escape(l)+'"\n' for l in s[:-1].split('\n'))+'.end\n'
wrap={'form19':encode}
labels={'form19':['FORM','Quiet batch FORM preprocessor interpreter / CPython WASI']}
controls=[
 ("#do i = 2,6,2\n#write \"i=\x60i'\"\n#enddo\n.end\n","i=2\ni=4\ni=6\n"),
 ("#procedure greet(a,b)\n#write \"\x60b' \x60a'\"\n#endprocedure\n#call greet(World,Hello)\n.end\n","Hello World\n"),
 ("#define v \"old\"\n#redefine v \"new\"\n#write \"%s\",\"\x60v'\"\n.end\n","new\n"),
 (encode("one\ntwo\n"),"one\ntwo\n")]
reject='#do n=1,4\n#write "bad"\n.end\n'
def register(reg):reg('form19','python',['-B','/tools/nova19c/form.py'],controls,'form-dev.github.io/form-docs/stable/manual/')
