S = [
 ("hook","rest",0.1),
 ("hook","say","If you find red thread, don't pull it.",0.45),
 ("who","say","It's tied to Nan Needle, the seamstress of Harrow Lake.",0.5),
 ("sign","say","The night the town froze, families ran.",0.4),
 ("tie","say","So she tied a red thread to every one of them. Nobody would get lost.",0.5),
 ("pull","say","Those threads are still tied. Pull one...",0.55),
 ("know","say","And she knows where you are.",0.6),
 ("walk","say","She never lifts her feet. She pulls herself along the thread, hand over hand.",0.55),
 ("door","say","So if the thread goes tight by itself...",0.7),
 ("door","say","She's already in your hallway.",0.65),
 ("wall","say","Now look at the pictures on her wall.",0.45),
 ("wall","sfx","hit"),
 ("wall","say","Those aren't pictures.",0.5),
 ("wall","say","They're the families. All together, just like she promised.",0.5),
 ("empty","say","And one frame is still empty.",0.55),
 ("end","sfx","hit"),
 ("end","say","Like and subscribe. Or tonight, she pulls back.",0.12),
 ("end","sfx","hit"),
 ("end","rest",0.75),
]
FLASH_ON, FLASH_GAP = 0.7, 0.5
VOICE, SPEED = "am_michael", 0.95
MOOD = {"hook":dict(wind=.4,tension=1.,strings=.7),"who":dict(wind=.35,tension=.7,strings=.3),"sign":dict(wind=1.5,tension=.7),"tie":dict(wind=1.2,tension=.8,strings=.3),"pull":dict(wind=.3,tension=1.,strings=.7,heart=.5),
 "know":dict(wind=.2,tension=1.2,strings=1.2,heart=.8),"walk":dict(wind=.9,tension=.9,strings=.5),"door":dict(wind=.25,tension=1.2,strings=1.,heart=.9),"wall":dict(wind=.2,tension=1.2,strings=1.3,heart=.6),"empty":dict(wind=.2,tension=1.3,strings=1.6,heart=1),"end":dict(wind=.3,tension=1.4,strings=1.8,heart=1)}
