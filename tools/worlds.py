"""Draw the twenty original voxel scenes and export Android resources."""

from pathlib import Path
from random import Random
from xml.etree import ElementTree as XML

from PIL import Image, ImageColor, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SHARED = ROOT / "shared/res"
WEAR = ROOT / "watchface/src/main/res"
FONT = Path("C:/Windows/Fonts/bahnschrift.ttf")
SIZE = 120

# Name, collection, description, sky top, horizon, feature accent.
WORLDS = [
    ("Meadow Rise", "Landscapes", "A bright meadow with terraced hills and a lone orchard tree.", "#1c68a1", "#9adbd5", "#a8e56e"),
    ("Crystal Arsenal", "Treasures", "Two forged tools and icy crystals in a blue mineral vault.", "#101f44", "#357b96", "#58e5e8"),
    ("Ember Rift", "Underground", "A lavafall pours through fractured pillars of basalt.", "#331325", "#a83e35", "#ff9a56"),
    ("Violet Wyvern", "Night", "A winged silhouette crosses a lavender moon.", "#15102e", "#634685", "#c99aff"),
    ("Moss Golem", "Creatures", "An amber-eyed stone guardian covered in moss.", "#1a3228", "#5c7746", "#bed86c"),
    ("Ore Veins", "Underground", "Amber, garnet and teal ore catch the light in a quarry.", "#252f48", "#57667c", "#ffbf6e"),
    ("Carpenter's Bench", "Treasures", "A workbench holds wood, tools and a folded blueprint.", "#321f24", "#8b5342", "#ffc768"),
    ("Lantern Mine", "Underground", "A lantern lights the tracks through a deep stone tunnel.", "#121a25", "#445560", "#ffa960"),
    ("Millbrook Village", "Landscapes", "A riverside hamlet with golden fields and a working mill.", "#2b7098", "#93d0b0", "#ffd284"),
    ("Copper Circuit", "Treasures", "Copper traces and glowing nodes laid into a dark board.", "#211a32", "#594057", "#ff9263"),
    ("Pasture Pals", "Creatures", "A woolly sheep and a little fox share a green pasture.", "#267b82", "#98d3a3", "#ffd098"),
    ("Tidal Shrine", "Landscapes", "A stepped stone shrine rests beneath a school of fish.", "#103751", "#35828e", "#79eee5"),
    ("Explorer's Kit", "Treasures", "Everyday expedition tools slotted into a lined travel case.", "#1b2535", "#455c69", "#c6ed8c"),
    ("Astral Gate", "Night", "An ancient ring opens onto a lattice of violet starlight.", "#15152d", "#553a6d", "#f2a8ff"),
    ("Granite Keep", "Landscapes", "A blue-bannered fortress stands above a mountain pass.", "#325379", "#9dbdc0", "#9ac9ff"),
    ("Canopy Lodge", "Landscapes", "A stilt lodge looks out from the crown of a jungle tree.", "#1b5350", "#77ac75", "#c2f28d"),
    ("Moonbound", "Night", "Little lantern spirits wander under a silver moon.", "#111e3c", "#344c70", "#a9c5fb"),
    ("Dune Archive", "Landscapes", "A sandstone archive rises above a field of shifting dunes.", "#95644f", "#f6c979", "#ffe0a2"),
    ("Frost Camp", "Landscapes", "A warm cabin, frosted pines and falling snow.", "#467798", "#bde9ed", "#d4f3ff"),
    ("Cloudstead", "Landscapes", "A tiny garden and a waterfall on a floating island.", "#245da0", "#8adddd", "#94f1cc"),
]


def blend(a, b, amount):
    a = ImageColor.getrgb(a) if isinstance(a, str) else a
    b = ImageColor.getrgb(b) if isinstance(b, str) else b
    return tuple(round(x + (y - x) * amount) for x, y in zip(a, b))


class Scene:
    def __init__(self, index):
        _, _, _, top, horizon, self.accent = WORLDS[index]
        self.rng = Random(5441 + index)
        self.image = Image.new("RGB", (SIZE, SIZE))
        self.pen = ImageDraw.Draw(self.image)
        for y in range(0, SIZE, 2):
            self.rect(0, y, SIZE, 2, blend(top, horizon, min(y / 96, 1)))
        for _ in range(235):
            x, y = self.rng.randrange(SIZE), self.rng.randrange(SIZE)
            base = self.image.getpixel((x, y))
            self.rect(x, y, self.rng.choice((1, 1, 2, 3)), 1,
                      blend(base, "#ffffff", self.rng.uniform(0.025, 0.16)))

    def rect(self, x, y, w, h, color):
        self.pen.rectangle((x, y, x + w - 1, y + h - 1), fill=color)

    def poly(self, points, color):
        self.pen.polygon(points, fill=color)

    def line(self, points, color, width=1):
        self.pen.line(points, fill=color, width=width)

    def cloud(self, x, y, scale=1, color="#d6f1ee"):
        for dx, dy, w, h in [(0, 4, 22, 3), (4, 2, 14, 4), (8, 0, 8, 5)]:
            self.rect(x + dx * scale, y + dy * scale, w * scale, h * scale, color)

    def sun(self, x, y, r, color):
        bevel = min(3, r-1)
        for dx, dy, w, h in [(-r, -r+bevel, 2*r, 2*r-2*bevel), (-r+bevel, -r, 2*r-2*bevel, 2*r)]:
            self.rect(x+dx, y+dy, w, h, color)
        if r >= 5:
            self.rect(x-r+4, y-r+5, r, 2, blend(color, "#ffffff", 0.55))

    def ridge(self, y, color, step=5, amplitude=18):
        height = y
        for x in range(0, SIZE, step):
            height = max(y-amplitude, min(y+amplitude, height+self.rng.choice((-3, -2, 0, 2, 3))))
            self.rect(x, height, step, SIZE-height, color)

    def block(self, x, y, w, h, depth, color, top=None, flecks=1):
        d = max(2, depth // 2)
        side = blend(color, "#0c1720", 0.40)
        self.poly([(x+w-1,y), (x+w+depth-1,y-d), (x+w+depth-1,y+h-d-1), (x+w-1,y+h-1)],side)
        self.poly([(x,y), (x+depth,y-d), (x+w+depth-1,y-d), (x+w-1,y)], top or blend(color,"#ffffff",.28))
        self.rect(x,y,w,h,color)
        self.rect(x,y,w,1,blend(color,"#ffffff",.17))
        self.rect(x,y+h-1,w,1,blend(color,"#0c1720",.26))
        for _ in range(w*h*flecks//45):
            px = x + self.rng.randrange(w)
            py = y + self.rng.randrange(h)
            self.rect(px, py, min(2, x+w-px), 1,
                      blend(color, self.rng.choice(("#ffffff","#102331")), self.rng.uniform(.09,.26)))

    def tree(self, x, y, size, green="#568d50", trunk="#79513c", snow=False):
        self.block(x+size//3,y-size//2,max(3,size//4),size//2,3,trunk)
        for layer, ratio in enumerate((1, .77, .49)):
            w = int(size * ratio)
            self.block(x+(size-w)//2, y-size//2-layer*size//5, w, max(4,size//5),
                       max(3,w//4), blend(green,"#102331",.11*(2-layer)), "#ddf7f4" if snow else None, 2)

    def house(self, x, y, w, wall="#b47f50", roof="#5b3c4a"):
        h = max(8, w//2)
        self.block(x,y-h,w,h,w//3,wall)
        self.block(x+w//3,y-h-5,w//3,5,w//3,roof)
        self.block(x-2,y-h-2,w+4,4,w//3,roof)
        self.rect(x+w//2-2,y-7,5,7,"#302a36")
        self.rect(x+2,y-h+4,4,4,"#ffdc91")
        self.rect(x+w-6,y-h+4,4,4,"#ffdc91")

    def crystal(self, x, y, size, color):
        self.poly([(x,y),(x+size//2,y-size),(x+size,y),(x+size//2,y+size//3)],color)
        self.poly([(x+size//2,y-size),(x+size,y),(x+size//2,y+size//3)],blend(color,"#1f2758",.39))
        self.line([(x+1,y),(x+size//2,y-size+1)],blend(color,"#ffffff",.55))

    def light(self, x, y, color):
        self.rect(x-4,y-4,9,9,blend(color,"#30243f",.68))
        self.rect(x-2,y-2,5,5,color)
        self.rect(x-1,y-1,2,2,"#fff3cb")

    def stars(self, count=50):
        for _ in range(count):
            x, y = self.rng.randrange(8,112), self.rng.randrange(10,77)
            self.rect(x,y,self.rng.choice((1,1,2)),1,self.rng.choice(("#a980cd","#a8bfd9","#dfdcee")))

    def turf(self, y, green="#517a48", soil="#564131"):
        self.ridge(y-6, blend(green, "#8ec49d", .35), 5)
        for x in range(-5, 120, 20):
            yy = y + self.rng.randrange(-2, 4)
            self.block(x, yy, 20, 120-yy, 9, soil, green, 3)
            self.rect(x, yy, 20, 3, green)
            for _ in range(6):
                px = x + self.rng.randrange(20)
                self.rect(px, yy-self.rng.randrange(1,4), 1, 3, blend(green,"#c7eb86",.47))

    def scattered_rocks(self, y, color, count=11):
        for _ in range(count):
            x = self.rng.randrange(-7,114)
            yy = y + self.rng.randrange(-8, 9)
            self.block(x,yy,self.rng.randrange(5,16),self.rng.randrange(3,9),5,color)


def meadow(s):
    s.sun(84,31,11,"#ffe29a")
    s.cloud(18,33,1)
    s.cloud(53,22,1,"#ade2e4")
    s.ridge(67,"#549891",6,12)
    s.ridge(74,"#437c6b",6,13)
    s.turf(91)
    s.tree(57,83,32,"#61954a")
    s.tree(26,86,14,"#79ad55")
    for x,y in ((21,83),(38,90),(48,87),(91,84),(96,88)):
        s.rect(x,y,2,2,"#ffc584")


def arsenal(s):
    s.ridge(71,"#253b65",7)
    s.scattered_rocks(77,"#386478",20)
    for x,y,z in [(16,55,9),(88,65,11),(27,75,10),(77,45,9),(95,39,7),(49,78,7)]:
        s.crystal(x,y,z,s.accent)
    for points,color,width in [([(35,62),(71,28)],"#112438",11), ([(39,58),(70,29)],"#88f8eb",6),
                               ([(40,62),(69,34)],"#319eb2",4), ([(32,48),(45,62)],"#568ca5",6),
                               ([(36,57),(27,68)],"#cf9566",5), ([(82,73),(92,49)],"#cc996d",4),
                               ([(82,45),(99,48),(103,56)],"#73d8de",6)]:
        s.line(points,color,width)


def ember(s):
    s.ridge(61,"#522e42")
    for x,y,w,h in [(3,34,13,58),(15,43,15,66),(31,27,10,66),(76,36,15,57),(100,43,20,56)]:
        s.block(x,y,w,h,6,"#643436",flecks=3)
    s.poly([(44,22),(59,22),(56,58),(66,69),(97,77),(90,91),(29,91),(30,78),(46,64)],"#ed603a")
    s.poly([(49,23),(55,23),(53,61),(58,71),(84,80),(52,82),(36,89),(38,78),(50,68)],"#ffe283")
    s.scattered_rocks(91,"#57333a",12)
    for x,y in ((27,59),(70,43),(76,63),(23,77),(90,71),(64,30)):
        s.light(x,y,s.accent)


def wyvern(s):
    s.stars()
    s.sun(70,38,18,"#bca9ea")
    s.ridge(80,"#3c305a",8)
    s.ridge(90,"#251f43",8)
    s.poly([(21,37),(34,37),(44,47),(55,48),(55,41),(59,36),(59,29),(67,37),
            (74,40),(68,44),(63,44),(63,52),(69,57),(76,50),(84,39),(98,40),
            (87,47),(84,57),(77,56),(73,64),(66,62),(56,66),(53,72),(42,72),
            (34,67),(44,68),(50,58),(43,58),(38,53),(34,56),(30,48)],"#23213c")
    s.line([(25,38),(36,41),(49,53),(56,53),(64,59),(71,57),(85,42),(96,41)],"#7b6baf",2)
    s.rect(62,40,4,2,"#fbc0fc")


def golem(s):
    s.ridge(68,"#375746",6)
    s.turf(91,"#668d4e","#314339")
    s.block(44,60,14,27,7,"#46595a")
    s.block(63,61,13,27,7,"#46595a")
    s.block(32,52,15,22,6,"#586d68", "#86a158", 3)
    s.block(74,52,15,22,6,"#5b6b65", "#86a158", 3)
    s.block(43,49,31,24,7,"#6b7b70","#94a35a",3)
    s.block(49,30,23,19,9,"#6b7d73","#a7b763",3)
    s.rect(52,37,16,4,"#344843")
    s.rect(53,38,4,2,"#ffc67a")
    s.rect(63,38,4,2,"#ffc67a")
    for x,y in [(38,51),(41,54),(52,31),(72,50),(69,53),(47,75),(81,53)]:
        s.rect(x,y,4,3,"#a1b961")


def ores(s):
    colors = ["#4f6273","#637184","#3e505f","#445863"]
    for row in range(9):
        for col in range(8):
            s.block(col*17-(row%2)*8-7,row*15,16,15,6,s.rng.choice(colors),flecks=3)
    for x,y,color in [(34,35,"#e49b60"),(70,36,"#73e7e1"),(53,54,"#ff7e90"),(83,63,"#ffce77"),(33,71,"#85b2ff")]:
        for _ in range(10):
            dx,dy = s.rng.randrange(-7,8),s.rng.randrange(-7,8)
            s.crystal(x+dx,y+dy,s.rng.randrange(3,6),color)


def bench(s):
    for y in range(10,122,12):
        s.block(0,y,120,12,3,"#805039",flecks=3)
    s.block(23,28,68,53,7,"#523c36","#b98456")
    s.block(27,31,60,45,5,"#a77850","#cb9460",2)
    s.rect(48,38,33,25,"#31546e")
    for x in range(50,80,4):
        s.line([(x,39),(x,61)],"#416481")
    for y in range(41,63,4):
        s.line([(49,y),(79,y)],"#416481")
    s.line([(56,55),(56,48),(69,48),(69,56),(62,56),(62,50)],"#cee5d5")
    s.line([(35,63),(49,49)],"#593835",5)
    s.line([(33,48),(45,55)],"#b0bfc2",6)
    s.block(63,68,15,5,4,"#ddb575")
    s.block(74,66,10,5,4,"#cda66f")


def mine(s):
    for row in range(9):
        for col in range(8):
            s.block(col*17-(row%2)*8-6,row*14,17,14,4,s.rng.choice(("#344452","#465663","#58636b")),flecks=2)
    s.poly([(30,87),(35,48),(43,36),(55,29),(68,29),(80,34),(90,46),(95,87)],"#182532")
    s.poly([(30,87),(56,66),(71,65),(95,87),(116,119),(7,119)],"#5e585b")
    for y in range(63,101,5):
        spread=(y-56)//2+7
        s.line([(63-spread,y),(64+spread,y)],"#987661",2)
    s.line([(58,64),(38,97)],"#b1aca0",2)
    s.line([(68,64),(89,97)],"#b1aca0",2)
    s.block(51,61,23,10,7,"#7a8691")
    s.rect(54,62,17,4,"#26313e")
    s.line([(39,39),(41,49)],"#b98960",2)
    s.light(41,52,"#ffbb67")


def village(s):
    s.cloud(16,29,1)
    s.cloud(75,25,1)
    s.ridge(62,"#5e9782",6)
    s.turf(85,"#83a051","#5e6141")
    s.poly([(56,61),(66,61),(70,69),(62,77),(68,96),(51,98),(51,83),(58,72)],"#5ab3b5")
    s.house(20,72,28)
    s.house(67,67,23,"#a27763","#775559")
    s.house(76,83,27,"#bf9862","#774956")
    s.line([(80,49),(101,63)],"#ddc292",2)
    s.line([(85,66),(96,46)],"#ddc292",2)
    for y in range(75,90,5):
        for x in range(20,46,4):
            s.rect(x+(y%3),y,2,3,"#efc36a")


def circuit(s):
    s.block(11,28,93,62,7,"#343445","#67525f",3)
    paths = [[(29,42),(43,42),(43,49),(53,49)],[(91,38),(79,38),(79,51),(66,51)],
             [(22,72),(40,72),(40,60),(51,60)],[(99,69),(83,69),(83,62),(67,62)],
             [(60,67),(60,78),(75,78)],[(48,32),(57,32),(57,44)]]
    for i, path in enumerate(paths):
        s.line(path,"#7c4152",5)
        s.line(path,"#f08c66",2)
        s.light(*path[0],s.accent)
        if i == 4:
            s.light(*path[-1],s.accent)
    s.block(51,47,18,19,4,"#7d5151","#d58763")
    s.rect(55,51,10,10,"#f29b6e")
    s.rect(57,53,6,6,"#ffdf9a")


def pasture(s):
    s.cloud(20,28)
    s.cloud(75,31)
    s.ridge(65,"#679b73",6,10)
    s.turf(86,"#789e58","#4e6549")
    for x in range(16,112,9):
        s.rect(x,66,2,12,"#c09c70")
    for y in (69,74):
        s.rect(12,y,100,1,"#d3ad7b")
    s.block(26,71,4,10,3,"#4c4f5d")
    s.block(42,71,4,10,3,"#4c4f5d")
    s.block(22,57,27,17,8,"#dedfd1","#fff2db",4)
    s.block(42,56,12,13,5,"#636776")
    s.rect(45,60,2,2,"#fff1df")
    s.rect(51,60,2,2,"#fff1df")
    s.block(70,70,24,11,6,"#cc7448")
    s.block(80,61,13,12,4,"#db834b")
    s.rect(81,57,4,5,"#9b5045")
    s.rect(89,57,4,5,"#9b5045")
    s.rect(85,66,2,2,"#292b42")
    s.rect(87,70,8,3,"#f6c69b")
    s.line([(72,73),(65,69),(60,70)],"#e9a16a",4)


def tidal(s):
    for x in (22,48,77,99):
        s.poly([(x,11),(x+2,11),(x-14,81),(x-23,81)],"#396f81")
    s.ridge(84,"#286074",9)
    for x,y,w in [(24,77,64),(32,70,50),(42,63,33),(49,49,20)]:
        s.block(x,y,w,8 if y>55 else 15,11,"#4d9b9a","#85c7bc",3)
    s.rect(55,54,10,10,"#286275")
    s.rect(58,54,4,5,"#a4e5d2")
    for x,y in [(26,43),(41,35),(78,34),(84,42),(97,50),(24,59),(69,27)]:
        s.rect(x,y,7,3,"#f2c38e")
        s.rect(x+5,y+1,1,1,"#674358")
        s.rect(x-2,y-1,2,5,"#d08286")
    for x,y in [(20,81),(94,80),(92,84),(100,81),(14,89)]:
        s.line([(x,y+6),(x,y),(x-3,y-2)],"#e895ab",2)


def kit(s):
    s.block(14,28,86,64,9,"#495b60","#7f8e76")
    s.rect(18,32,78,55,"#273441")
    for row in range(2):
        for col in range(3):
            x,y=22+col*24,36+row*24
            s.rect(x,y,20,20,"#46575c")
            s.rect(x+2,y+2,16,16,"#192631")
    s.line([(28,49),(36,41)],"#e3ab79",4)
    s.line([(30,39),(39,46)],"#adddd6",4)
    s.crystal(51,46,8,"#7eedc9")
    s.block(75,43,9,7,3,"#d19553")
    s.rect(28,66,8,9,"#ba795d")
    s.rect(30,64,4,3,"#ffc284")
    s.sun(55,68,5,"#c0d799")
    s.line([(52,71),(58,65)],"#365365",2)
    s.rect(75,64,9,10,"#c4ccb2")
    s.rect(77,67,5,1,"#526979")
    s.rect(77,70,5,1,"#526979")


def gate(s):
    s.stars()
    for radius in range(26,1,-2):
        s.sun(60,52,radius,blend("#51287f","#e3a0ee",1-radius/27))
    for x,y in [(42,31),(36,38),(31,45),(31,58),(35,65),(43,71),
                (54,74),(66,74),(77,69),(84,62),(88,54),(86,45),
                (81,37),(73,30),(63,27),(52,27)]:
        s.block(x,y,8,6,4,"#533b75","#9579b5",2)
    for i in range(25):
        x,y=s.rng.randrange(37,84),s.rng.randrange(34,71)
        if (x-60)**2+(y-52)**2<490:
            s.rect(x,y,2,1,"#efb6f8")
    s.scattered_rocks(89,"#442e59")


def keep(s):
    s.cloud(19,28,1)
    s.cloud(70,32,1)
    s.ridge(58,"#637d91",6,10)
    s.turf(86,"#718964","#414759")
    s.block(37,55,46,27,7,"#849195","#a6b0b1",3)
    for x in (26,76):
        s.block(x,45,18,38,9,"#85939d","#b1bec2",4)
        for dx in range(0,18,7):
            s.block(x+dx,42,4,5,4,"#b5c1c1")
        s.rect(x+7,53,3,7,"#424c62")
        s.rect(x+7,66,3,6,"#424c62")
    for y in (58,64,70,76):
        s.line([(44,y),(75,y)],"#627580")
    s.rect(55,68,13,15,"#384359")
    s.rect(58,64,7,5,"#384359")
    s.line([(60,56),(60,36)],"#524958",2)
    s.rect(61,36,14,8,"#79bbe1")
    s.rect(65,39,4,2,"#d8f2ed")


def canopy(s):
    s.cloud(71,24,1,"#a5d9bc")
    s.ridge(64,"#56916d",5)
    s.ridge(79,"#32685d",6)
    s.tree(8,94,24,"#39735a")
    s.tree(91,89,24,"#42785c")
    s.block(57,54,10,45,7,"#6f553f",flecks=3)
    for x,y,w in [(30,43,34),(48,33,37),(63,38,29),(30,51,35),(62,46,32)]:
        s.block(x,y,w,9,w//4,"#5a9757","#85b765",3)
    s.house(44,71,35,"#b78459","#664849")
    s.block(40,71,46,4,6,"#9a703e")
    for x in (49,55):
        s.rect(x,75,2,15,"#c09563")
    for y in (77,81,85,89):
        s.rect(49,y,8,1,"#d1a879")
    for x,y,h in [(34,49,13),(42,50,9),(90,47,11),(88,53,16)]:
        s.rect(x,y,2,h,"#7baa6a")


def moon(s):
    s.stars()
    s.sun(62,35,14,"#d7e7ef")
    s.rect(55,31,6,5,"#a6bfd5")
    s.rect(64,38,5,3,"#b6cddf")
    s.ridge(75,"#253f56")
    s.turf(87,"#38575c","#29394b")
    for x in (15,84):
        s.tree(x,83,17,"#315362","#495569")
    for x,y,w in [(34,67,13),(66,63,17),(82,74,9)]:
        s.rect(x-2,y-2,w+4,w+4,"#4b6687")
        s.block(x,y,w,w,4,"#a9cce7","#e4f4f4")
        s.rect(x+3,y+4,2,3,"#34496a")
        s.rect(x+w-5,y+4,2,3,"#34496a")
        s.rect(x+4,y+w,2,2,"#9bb2d8")


def dune(s):
    s.sun(80,30,12,"#ffdd8b")
    s.ridge(67,"#c99065",7,13)
    s.ridge(77,"#daa373",8,15)
    s.ridge(88,"#e2b27d",8,15)
    for x,y,w in [(28,78,57),(34,69,46),(42,60,31),(48,52,20),(53,45,12)]:
        s.block(x,y,w,9,w//4,"#c39964","#f7d399",5)
    s.block(50,70,17,15,4,"#dfb683")
    s.rect(54,73,9,14,"#6b4d4a")
    for x,y in [(23,74),(87,74),(98,80)]:
        s.block(x,y,4,12,3,"#618457")
        s.rect(x-3,y+3,5,2,"#70955c")


def frost(s):
    s.cloud(15,25,1)
    s.cloud(75,31,1)
    s.ridge(66,"#86b1c6",6)
    s.turf(90,"#d6eded","#798f9c")
    for x,y,w in [(16,79,22),(79,83,22),(34,73,15),(96,77,15)]:
        s.tree(x,y,w,"#47767a","#676974",True)
    s.house(42,81,31,"#a67462","#9bc1cc")
    s.block(62,65,5,7,3,"#8c6970","#dbecee")
    for _ in range(62):
        x,y=s.rng.randrange(10,110),s.rng.randrange(22,89)
        s.rect(x,y,s.rng.choice((1,1,2)),1,"#edf5f1")


def cloudstead(s):
    s.cloud(9,57,1)
    s.cloud(81,35,1)
    s.cloud(71,83,1,"#9fdbe8")
    s.poly([(24,65),(75,65),(93,58),(81,78),(69,83),(55,90),(48,85),
            (38,84),(34,77)],"#70575a")
    s.block(24,62,52,8,17,"#65844e","#9fbe65",4)
    s.block(34,70,34,7,11,"#8e6756",flecks=3)
    s.block(43,77,23,5,7,"#76565a",flecks=3)
    s.poly([(68,64),(75,64),(75,73),(72,77),(72,91),(70,93),(70,106),
            (65,108),(65,89),(67,84),(67,74)],"#5dc8d9")
    s.rect(71,65,2,12,"#b0f7e5")
    s.tree(33,66,24,"#568b52")
    s.block(64,59,10,5,5,"#dda254")
    s.rect(69,61,2,2,"#f8dc88")
    s.cloud(8,76,1,"#b9e9e9")


ILLUSTRATIONS = [
    meadow, arsenal, ember, wyvern, golem, ores, bench, mine, village, circuit,
    pasture, tidal, kit, gate, keep, canopy, moon, dune, frost, cloudstead,
]


def art(index):
    scene = Scene(index)
    ILLUSTRATIONS[index](scene)
    for y in range(SIZE):
        for x in range(SIZE):
            radius = ((x-59.5)**2 + (y-59.5)**2)**.5
            dark = max(0, (radius-42)/100) + max(0, min(.87, (y-68)/36))
            color = scene.image.getpixel((x,y))
            scene.image.putpixel((x,y), blend(color, "#0b141c", min(.92,dark)))
    return scene.image.resize((480,480),Image.Resampling.NEAREST)


def dial(image, size=480, clock="10:08"):
    image = image.resize((size,size),Image.Resampling.NEAREST)
    pen = ImageDraw.Draw(image)
    font = ImageFont.truetype(str(FONT),round(size*.185))
    font.set_variation_by_name("Bold")
    pen.text((size/2, size*.783),clock,anchor="mm",font=font,fill="#fff8ed")
    clipped = Image.new("RGB",(size,size),"#000000")
    mask = Image.new("L",image.size)
    ImageDraw.Draw(mask).ellipse((0,0,size-1,size-1),fill=255)
    clipped.paste(image,mask=mask)
    return clipped


def xml_save(root, path):
    XML.indent(root,space="    ")
    path.parent.mkdir(parents=True,exist_ok=True)
    XML.ElementTree(root).write(path,encoding="utf-8",xml_declaration=True)


def export():
    drawables = SHARED / "drawable-nodpi"
    drawables.mkdir(parents=True,exist_ok=True)
    resources = XML.Element("resources")
    XML.SubElement(resources,"string",name="app_name").text = "Craft Watch Face"
    for key,index in (("world_names",0),("world_categories",1),("world_descriptions",2),("world_accents",5)):
        array = XML.SubElement(resources,"string-array",name=key)
        for world in WORLDS:
            XML.SubElement(array,"item").text = world[index].replace("'","\\'")
    watch = XML.Element("WatchFace",width="480",height="480")
    configs = XML.SubElement(watch,"UserConfigurations")
    options = XML.SubElement(configs,"ListConfiguration",id="world",displayName="world_label",defaultValue="0")
    XML.SubElement(resources,"string",name="world_label").text = "World"
    stage = XML.SubElement(watch,"Scene",backgroundColor="#000000")
    landscape = XML.SubElement(stage,"Group",name="World artwork",x="0",y="0",width="480",height="480",alpha="255")
    XML.SubElement(landscape,"Variant",mode="AMBIENT",target="alpha",value="0")
    choices = XML.SubElement(landscape,"ListConfiguration",id="world")
    for i,world in enumerate(WORLDS):
        key=f"world_{i+1:02}"
        name=f"{key}_name"
        image=art(i)
        image.save(drawables / f"{key}.png",optimize=True)
        XML.SubElement(resources,"string",name=name).text = world[0].replace("'","\\'")
        XML.SubElement(options,"ListOption",id=str(i),displayName=name,screenReaderText=name,icon=f"{key}_swatch")
        swatch_dir = WEAR/"drawable-nodpi"
        swatch_dir.mkdir(parents=True,exist_ok=True)
        dial(image,128).save(swatch_dir/f"{key}_swatch.png",optimize=True)
        option = XML.SubElement(choices,"ListOption",id=str(i))
        part = XML.SubElement(option,"PartImage",x="0",y="0",width="480",height="480")
        XML.SubElement(part,"Image",resource=key)
        if i == 0:
            dial(image,480).save(swatch_dir/"preview.png",optimize=True)
            dial(image,512).save(drawables/"app_icon.png",optimize=True)
    for ambient in (False,True):
        clock = XML.SubElement(stage,"DigitalClock",x="0",y="0",width="480",height="480")
        time = XML.SubElement(clock,"TimeText",x="45",y="327" if not ambient else "183",width="390",height="98",
                              format="hh:mm",hourFormat="SYNC_TO_DEVICE",align="CENTER",alpha="0" if ambient else "255")
        XML.SubElement(time,"Variant",mode="AMBIENT",target="alpha",value="255" if ambient else "0")
        XML.SubElement(time,"Font",family="SYNC_TO_DEVICE",size="85" if not ambient else "72",
                       weight="BOLD",color="#fff8ed" if not ambient else "#b0b8bd")
    xml_save(resources,SHARED/"values/worlds.xml")
    xml_save(watch,WEAR/"raw/watchface.xml")


if __name__ == "__main__":
    export()
