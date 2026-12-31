from json import dumps

def greyalien(s):
    assert s.endswith('\n')
    body = s[:-1].encode('unicode_escape').decode('ascii').replace('"',r'\"')
    return 'fn main() { print("' + body + '"); }\n'

def formalang(s):
    assert s.endswith('\n')
    return 'print(' + dumps(s[:-1],ensure_ascii=False) + ');\n'

wrap = {'greyalien':greyalien,'formalang':formalang}
labels = {'greyalien':['Greyalien','JROChub/greyalien-prototype'],'formalang':['FormaLang','parim2250/FormaLang-self-explaining-programming-language-and-interactive-compiler']}
files = {'greyalien':'greyrun','formalang':'formarun'}
samples = {
    'greyalien':[('fn main() { let n: Int = 7; print(n * 6); }','42\n'),('fn add(a: Int, b: Int) -> Int { return a + b; } fn main() { print(add(5,9)); }','14\n')],
    'formalang':[('int x = 6; print(x * 7);','42\n'),('int twice(int n) { return 2*n; } print(twice(8));','16\n')],
}
def register(reg):
    for id,(label, repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh20/'+files[id]+'.py'],samples[id],'github.com/'+repo)
