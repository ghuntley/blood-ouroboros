from json import dumps
def easyec(s):
    assert s.endswith('\n') and '\n' not in s[:-1]
    body = s[:-1] if s.startswith('log ') else dumps(s[:-1],ensure_ascii=False)
    return 'show ' + body + '\n'
def easyvadik(s):
    assert s.endswith('\n') and '\n' not in s[:-1]
    table={ord(c):r'\x%02x'%ord(c) for c in '"\'\\{};#'}
    return "log '" + s[:-1].translate(table) + "'\n"
wrap={'easyec':easyec,'easyvadik':easyvadik}
labels={'easyec':['Easy Code','nztools-rehan/easy-code'],'easyvadik':['Easypy','VadikGoel/easypy-lang']}
files={'easyec':'ecrun','easyvadik':'eprun'}
samples={
'easyec':[('fix n = 6\nshow n * 7','42\n'),('repeat 2\n    show "hello"','hello\nhello\n')],
'easyvadik':[('var n = 6\nlog n * 7','42\n'),('loop 2 times { log "hi" }','hi\nhi\n')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh26/'+files[id]+'.py'],samples[id],'github.com/'+repo)
