def scenic(s):
    return 'ego = new Object\nparam text = '+repr(s)+'\nprint(globalParameters.text, end="")\n'
labels={'scenic':['Scenic','Independent deterministic Scenic object and parameter subset / CPython WASI']}
wrap={'scenic':scenic}
controls=[
('ego = new Object at (1, 2)\np = new Object at (4, 6)\nd = distance from ego to p\nrequire d > 4\nprint(d)','5.0\n'),
('param width = 4\nego = new Object at (0, 0, 0)\ncar = new Object at (0, globalParameters.width * 2, 6)\nd = distance to car\nprint(d)','10.0\n'),
('param color = "blue"\nego = new Object\nprint(globalParameters.color + "!")','blue!\n'),
(scenic('A"B\'C\\D\n'),'A"B\'C\\D\n')]
def register(reg):
    reg('scenic','python',['-B','/tools/comet04c/main.py'],controls,'docs.scenic-lang.org/en/latest/reference/statements.html')
