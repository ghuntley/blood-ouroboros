import re
def prog(code):return code+'\n% --NEGATIVE--: --NEGATIVE--\n'
def encode(s):
    assert s and '\x00' not in s
    data=' '.join(str(ord(x)) if x in ('"','#','\n','\r','\t') else '"'+x+'"' for x in re.split('(["#\n\r\t])',s) if x)
    return prog('/jump again\n% data: '+data+' 0\n% pos: data\n% inc: -1\nagain: /push *pos\n/exec inc\n/sub inc pos\n/jump *pos done\n/jump again\ndone: /halt')
wrap={'oisc2bis':encode}
labels={'oisc2bis':['OISC:2bis','OISC:2bis symbolic assembler and stack coprocessor / CPython WASI']}
controls=[
(prog('/jump s\n% n: 7\n% m: 6\n% mul: 12\n% out: -2\ns: /push n\n/push m\n/exec mul\n/exec out\n/halt'),'42'),
(prog('/jump s\n% n: 3\n% one: 1\n% out: -2\ns: /call show\n/sub one n\n/jump n end\n/jump s\nshow: /push n\n/exec out\n/ret\nend: /halt'),'321'),
(encode('a"#\\\n'),'a"#\\\n')]
negative=prog('/push missing\n/halt')
def register(reg):reg('oisc2bis','python',['-B','/tools/spire48634a/run.py'],controls,'esolangs.org/w/index.php?title=OISC:2bis&oldid=104327')
def csv_emit(s):
    if not hasattr(s,'payload'):return encode(s)
    data=' '.join(str(ord(x)) if x in ('"',"'","#",'\n','\r','\t') else "'"+x+"'" for x in re.split("""(["'#\n\r\t])""",s.payload) if x)
    return prog("""/jump begin
% data: """+data+""" 0
% pos: data
% inc: -1
% num: -2
% sep: 44
% a: 111 117 116 32 0
% q: a
% nl: 10
begin: /push *q
/exec inc
/sub inc q
/jump *q show
/jump begin
show: /push *pos
/exec num
/sub inc pos
/jump *pos done
/push sep
/exec inc
/jump show
done: /push nl
/exec inc
/halt""")
wrap['oisc2bis']=csv_emit
