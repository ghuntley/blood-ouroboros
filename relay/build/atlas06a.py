import json
def mond(s):
    return 'print('+json.dumps(s)+');\n'
wrap={'mond':mond}
labels={'mond':['Mond','Mond string prototype and console subset / CPython WASI']}
controls=[
('print("ABC".substring(1,42), "xyz".replace("", "a"));','BCxyz'),
('var s = " aBC "; print(s.trim().toUpper(),s.length());','ABC5'),
('print("abcdef".substring(1,3).toLower().replace("c","_"), "Aa".charCodeAt(0));','b_d65'),
('print("Hello".insert(1,"ow").indexOf("ell"));','3'),
(mond('a "b"\n\\c\t东北'),'a "b"\n\\c\t东北')]
def register(reg):
    reg('mond','python',['-B','/tools/atlas06a/mond.py'],controls,'github.com/Rohansi/Mond/tree/7a32062ec2571b3619957738796f625893d038f7')
