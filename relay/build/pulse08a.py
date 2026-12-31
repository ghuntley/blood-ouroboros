import json
class Framed(str): pass
def frame(x,y):
    if hasattr(x,'payload'):
        core=getattr(x,'core',str(x))
        assert y.count(core)==1
        y=Framed(y)
        y.core=core
        y.payload=x.payload
        y.left,y.right=y.split(core)
    return y
def ocaml(x):
    import orbit37b,orbit15d
    if not isinstance(x,Framed):return orbit37b.ocaml(x)
    return orbit15d.ocaml(x.left)+orbit37b.ocaml(orbit37b.branch(x.payload))+orbit15d.ocaml(x.right)
def ddp08(s):
    return frame(s,'Binde "Duden/Ausgabe" ein.\nSchreibe '+json.dumps(s,ensure_ascii=False)+'.\n')
wrap={'ddp08':ddp08,'ocaml':ocaml}
labels={'ddp08':['Die Deutsche Programmiersprache','Original typed DDP statement subset / CPython WASI']}
negative={'ddp08':('Die Zahl z ist "B".','wrong type')}
def register(reg):
    reg('ddp08','python',['-B','/tools/pulse08a/main.py'],[
       ('Binde "Duden/Ausgabe" ein.\nDie Zahl z ist 22.\nSchreibe die Zahl z auf eine Zeile.','22\n'),
       ('Binde "Duden/Ausgabe" ein.\nDer Text t ist "22" verkettet mit "4".\nSchreibe den Text t.','224'),
       ('Binde "Duden/Ausgabe" ein.\nDie Zahl z ist 40.\nSpeichere z plus 2 in z.\nSchreibe z.','42'),
       ('Binde "Duden/Ausgabe" ein.\nFür jede Zahl i von 1 bis 3, mache:\n    Schreibe i.','123'),
       (ddp08('say "hi"\n'),'say "hi"\n')
    ],'esolangs.org/w/index.php?title=Die_Deutsche_Programmiersprache&oldid=147839')
