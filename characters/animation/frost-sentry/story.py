S = [
 ("hook","rest",0.2),
 ("hook","say","Never thank the Frost Sentry.",0.55),
 ("march","say","He looks like a hero. Twelve feet tall. Wood, iron, and ice.",0.7),
 ("sign","say","You'll find him in Harrow Lake. A town that froze solid, in one night.",0.6),
 ("shop","say","A toymaker built him, to guard the gate. That last night, he wound the key, and gave one order.",0.35),
 ("shop","say","Nobody leaves, until I get back.",0.6),
 ("shop","say","He never came back.",0.8),
 ("house","say","So the Sentry still marches. Stiff legs. Slow steps. Around one house, every night.",0.9),
 ("window","say","First, you hear the key turning. Then, his shadow crosses your window.",0.5),
 ("window","say","And you think, he's protecting me.",1.0),
 ("above","say","But look at his boot prints. They go around the house. They never walk away.",0.5),
 ("above","say","He isn't keeping something out.",0.35),
 ("above","sfx","hit"),
 ("above","say","He's keeping you in.",1.0),
 ("others","say","Open the door to thank him, and he'll step aside. So you can meet the last ones who did.",0.2),
 ("others","sfx","hit"),
 ("others","rest",1.5),
 ("end","say","Like and subscribe. Or tonight, he guards your door.",0.25),
 ("end","sfx","hit"),
 ("end","rest",1.0),
]
FLASH_ON, FLASH_GAP = 0.7, 0.5
VOICE, SPEED = "am_michael", 0.92
TEXT_ON_SCREEN = set()
MOOD = {
 "hook":dict(wind=1.1,tension=.9,strings=.4), "march":dict(wind=1.2,tension=.9), "sign":dict(wind=1.3,tension=.5),
 "shop":dict(wind=.35,tension=.7,strings=.3), "house":dict(wind=1.1,tension=.8), "window":dict(wind=.3,tension=1.0,strings=.8,heart=.8),
 "above":dict(wind=.9,tension=1.1,strings=1.0), "others":dict(wind=1,tension=1.3,strings=1.8,heart=1), "end":dict(wind=.7,tension=1.3,strings=1.6,heart=1),
}
