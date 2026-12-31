def main(body):
    return 'class Example {\n def static void main(String[] args) {\n'+body+'\n }\n}\n'
esc={i:'\\u%04X'%i for i in [*range(32),127]}
esc.update({9:'\\t',10:'\\n',13:'\\r',39:"\\'",92:'\\\\'})
def xtend(s):
    assert s.isascii()
    parts=[]
    i=0
    while i<len(s):
        j=min(i+8192,len(s))
        cut=s.rfind('__INSERT_TABLE__',max(i,j-15),min(len(s),j+15))
        if i<cut<j<cut+16:j=cut
        parts.append(s[i:j].translate(esc))
        i=j
    return main("val parts = #['"+"','".join(parts)+"']\nparts.forEach[ item | print(item) ]")
wrap={'xtend':xtend}
labels={'xtend':['Xtend','Xtend immutable lists and lambda iteration subset / CPython WASI']}
tests=[
 (main('val nums = #[2,3,7]\nnums.map[n | n*6].reverseView.forEach[println(it)]'),'42\n18\n12\n'),
 (main("val words = #['cat','dog']\nwords.forEach[word, i | print(word.toUpperCase + i)]"),'CAT0DOG1'),
 (main("val xs = #['abc', 'q']\nprint(xs.get(0).length + xs.last.length)"),'4'),
 (xtend('a"b\'c\\d\ne'),'a"b\'c\\d\ne')]
def register(reg):
    reg('xtend','python',['-B','/tools/atlas03e/xtend.py'],tests,'eclipse.dev/Xtext/xtend/documentation/203_xtend_expressions.html')
