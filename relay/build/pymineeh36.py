def homolang(s):
    assert s.endswith('\n') and '\n' not in s[:-1]
    return "show '"+s[:-1]+"'\n"
def genia24(s):
    assert s.endswith('\n')
    body=s[:-1].encode('unicode_escape').decode('ascii').replace('"',r'\x22').replace("'",r'\x27')
    return 'print("'+body+'");\n'
wrap={'homolang':homolang,'genia24':genia24}
labels={'homolang':['Homo','karthiksreenivasanp/homo-lang'],'genia24':['GENIA','m0smith/genia-12-2024']}
files={'homolang':'hrun','genia24':'genrun'}
samples={
'homolang':[('set n as 6\nshow n * 7','42\n'),('set name as "Ada"\nshow "hi {name}"','hi Ada\n')],
'genia24':[('x = 7; print(x * 6);','42\n'),('print("a" + "b");','ab\n')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh36/'+files[id]+'.py'],samples[id],'github.com/'+repo)
