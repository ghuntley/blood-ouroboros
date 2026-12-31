def hamri(s):
    assert s.endswith('\n') and "'" not in s and '"' not in s and '\n' not in s[:-1]
    return "kwanzachapa'" + s[:-1] + "'kwisha\n"
wrap={'hamri':hamri}
labels={'hamri':['Hamri','Hamri-language/Hamri']}
files={'hamri':'hamrirun'}
samples={'hamri':[('kwanza\n    chapa "hello"\nkwisha\n','hello\n'),('kwanza\n    n = 7\n    chapa n * 6\nkwisha\n','42\n')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh32/'+files[id]+'.py'],samples[id],'github.com/'+repo)

def zephyr_hamri(s):
    prefix, text, suffix = s.split("'")
    assert '"' not in text and '{' not in prefix + suffix
    return prefix + "'{payload = \"" + text + "\"}{payload}'" + suffix
