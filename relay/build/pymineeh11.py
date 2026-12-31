def haellang(s):
    assert s.endswith('\n')
    code = 'hent-ut-pytonslange-funksjon "builtins" å-kallen-for b i-samma-slengen.\n'
    code += 'q ære-samma-som kjør b dått chr med 34 å-det-var-det.\n'
    return code + 'spøtt-ut "' + s[:-1].replace('"', '" plussær q plussær "') + '".\n'

wrap = {'haellang':haellang}
labels = {'haellang':['Hællang','Futhark-AS/haellang']}
files = {'haellang':'hrun'}
samples = {'haellang':[
    ('spøtt-ut 6 gangær 7.', '42\n'),
    ('x ære-samma-som 8. spøtt-ut x plussær 4.', '12\n'),
]}
def register(reg):
    for id, (label, repo) in labels.items():
        reg(id, 'python', ['-B','/tools/pymineeh11/'+files[id]+'.py'], samples[id], 'github.com/'+repo)
