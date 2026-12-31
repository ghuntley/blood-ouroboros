"""Genshi NewTextTemplate expressions leave the dynamic table unchanged."""
def encode(s):
    # Interpolate special characters to avoid accidental directives.
    data=s.translate({92:'${chr(92)}',36:'${chr(36)}',123:'${chr(123)}'})
    return '{% if True %}'+data+'{% end %}'
labels={'genshitext':['Genshi Text','Genshi 0.7.12 NewTextTemplate / CPython WASI']}
wrap={'genshitext':encode}
controls=[
 ('{% for i in range(4) %}${i*i},{% end %}', '0,1,4,9,'),
 ('{% if 5<2 %}no{% end %}{% if 5>2 %}yes{% end %}','yes'),
 ('${"Ouroboros"[::-1]} $$${3*7}', 'soroboruO $21'),
 (encode('text " {} $ \\ \nλ'),'text " {} $ \\ \nλ')]
def register(reg):
    reg('genshitext','python',['-B','/tools/atlas41a/run.py'],controls,'pypi.org/project/Genshi/0.7.12/')
