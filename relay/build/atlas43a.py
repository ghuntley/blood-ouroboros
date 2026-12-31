def abl(s):
    assert s.isascii()
    esc={c:'~%03o'%c for c in [*range(32),34,92,123,126,127]}
    return 'PUT CONTROL "' + s.translate(esc) + '".\n'

wrap={'openedgeabl':abl}
labels={'openedgeabl':['OpenEdge Advanced Business Language','ABL PUT CONTROL and character expressions subset / CPython WASI']}
controls={
'openedgeabl':[
('PUT CONTROL CAPS(SUBSTRING("abcde", 2, 3)) CHR(33) "~n".','BCD!\n'),
('put control lc("X" + "YZ") "~041".','xyz!'),
(abl('Test "~{}"\\\n'),'Test "~{}"\\\n')]}
refs={'openedgeabl':'docs.progress.com/bundle/openedge-abl-reference-128/page/PUT-statement.html'}
def register(reg):
    for name in wrap:
        reg(name,'python',['-B','/tools/atlas43a/strings.py',name],controls[name],refs[name])
