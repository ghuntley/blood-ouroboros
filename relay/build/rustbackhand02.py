def backhand(s):
    return 'W"'+s.replace('"','"\'""')+'"rH'
wrap={'backhand':backhand}
labels={'backhand':['Backhand','Ouroboros Rust (Backhand specification)']}
def register(reg):
    reg('backhand','rustbackhand02',[],[
        ('1O.1+@','2'),
        ('W67*h','42'),
        ('W7)5&( &+h','12'),
        ('W3&4)(&*h','12'),
        ('W"abc"rH','abc'),
        (backhand('Hi "世界"!\n'),'Hi "世界"!\n')
    ],'github.com/GuyJoKing/Backhand/tree/8703a6d384005e18b0b87fd1360c241b9326ae07')
