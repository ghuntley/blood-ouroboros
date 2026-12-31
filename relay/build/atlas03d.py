def main(body):
    return 'import ballerina/io;\npublic function main() {\n'+body+'\n}\n'
esc={i:'\\u{%X}'%i for i in [*range(32),127]}
esc.update({9:'\\t',10:'\\n',13:'\\r',34:'\\"',92:'\\\\'})
def ballerina(s):
    assert s.isascii()
    parts=[]
    i=0
    while i<len(s):
        j=min(i+8192,len(s))
        cut=s.rfind('__INSERT_TABLE__',max(i,j-15),min(len(s),j+15))
        if i<cut<j<cut+16:j=cut
        parts.append(s[i:j].translate(esc))
        i=j
    return main('string[] chunks = ["'+'","'.join(parts)+'"];\nforeach string chunk in chunks { io:print(chunk); }')
wrap={'ballerina':ballerina}
labels={'ballerina':['Ballerina','Typed arrays and foreach subset / CPython WASI']}
tests=[
 (main('int[] scores = [10, 8, 3]; int total = 0; foreach int score in scores { total += score * 2; } io:println(total);'),'42\n'),
 (main('string[] names = ["Ada", "Bob"]; foreach string person in names { io:print(person[0], person.length()); }'),'A3B3'),
 (main('string hello = "Hi" + "\\u{21}"; io:print(hello[2], hello);'),'!Hi!'),
 (ballerina('x"y\n\\z\t'),'x"y\n\\z\t')]
def register(reg):
    reg('ballerina','python',['-B','/tools/atlas03d/ballerina.py'],tests,'ballerina.io/learn/by-example/foreach-statement/')
