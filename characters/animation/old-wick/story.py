S = [
 ("hook","rest",0.1),
 ("hook","say","Never leave just one light on.",0.45),
 ("who","say","Old Wick lit the lamps in Harrow Lake.",0.4),
 ("sign","say","The night the town froze, every lamp blew out. Except one.",0.4),
 ("sign","say","He put that flame in his lantern, and went looking for more.",0.45),
 ("walk","say","Now he walks your street. He leans so far forward, he should fall.",0.55),
 ("houses","say","He takes the light from every house. One by one.",0.45),
 ("houses","say","But the house with only one light? He saves that for last.",0.5),
 ("window","say","So if a lantern stops outside your window, don't look at the flame.",0.65),
 ("reveal","sfx","hit"),
 ("reveal","say","It isn't a flame.",0.55),
 ("reveal","say","It's the last person who left one light on. Still looking for the way home.",0.6),
 ("end","sfx","hit"),
 ("end","say","Like and subscribe. Or tonight, yours is the last light on.",0.2),
 ("end","sfx","hit"),
 ("end","rest",0.7),
]
FLASH_ON, FLASH_GAP = 0.7, 0.5
VOICE, SPEED = "am_michael", 0.95
MOOD = {"hook":dict(wind=.7,tension=1.,strings=.5),"who":dict(wind=.9,tension=.7),"sign":dict(wind=1.4,tension=.7),"walk":dict(wind=.8,tension=.9,strings=.4),
 "houses":dict(wind=.7,tension=.9,strings=.6),"window":dict(wind=.3,tension=1.1,strings=1.,heart=.8),"reveal":dict(wind=.3,tension=1.3,strings=1.6,heart=1),"end":dict(wind=.4,tension=1.4,strings=1.8,heart=1)}
