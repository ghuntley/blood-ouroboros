def eyeinterop(s):
    assert s.endswith('\n') and ',' not in s and '\n' not in s[:-1]
    return 'output("'+s[:-1]+'")\n'
wrap={'eyeinterop':eyeinterop}
labels={'eyeinterop':['Eye','Dwijottam-Lodh/EYE_interpreter']}
files={'eyeinterop':'erun'}
samples={'eyeinterop':[('_mem{1} = 7\noutput(*,_mem{1},6)','42\n'),('output(++,"abc","xyz")','abcxyz\n')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh37/'+files[id]+'.py'],samples[id],'github.com/'+repo)
