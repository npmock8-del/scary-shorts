# The numbers are the trick: the narrator counts one to nine in plain sight, and the monster moves on each one.
S = [
 ("hook","rest",0.12),
 ("hook","say","Don't count your stairs tonight.",0.45),
 ("who","say","One.",0.35),
 ("who","say","The Stair Child. He never lost a game of hide and seek.",0.45),
 ("sign","say","Two.",0.3),
 ("sign","say","He lived in Harrow Lake. The night it froze, he was hiding at the top of the stairs.",0.4),
 ("wait","say","Three.",0.35),
 ("wait","say","Four.",0.3),
 ("wait","say","He was waiting for someone to count to ten. The cold got there first.",0.7),
 ("crawl","say","Five.",0.3),
 ("crawl","say","So he's still playing. And he only moves, when he hears the next number.",0.4),
 ("crawl","say","Six.",0.3),
 ("crawl","say","Hands first. Then the rest of him.",0.6),
 ("home","say","Seven.",0.3),
 ("home","say","Every night, your stairs grow one more step. So there's always one left to count.",0.6),
 ("reveal","say","Eight.",0.45),
 ("reveal","say","Did you notice? I've been counting this whole time.",0.5),
 ("reveal","say","And so have you.",0.7),
 ("end","sfx","hit"),
 ("end","say","Nine.",0.6),
 ("end","say","Like and subscribe. Or tonight, he hears you say ten.",0.15),
 ("end","sfx","hit"),
 ("end","rest",0.8),
]
FLASH_ON, FLASH_GAP = 0.7, 0.5
VOICE, SPEED = "am_michael", 0.95
MOOD = {
 "hook":dict(wind=.3,tension=1.,strings=.5), "who":dict(wind=.25,tension=.8), "sign":dict(wind=1.3,tension=.6),
 "wait":dict(wind=.7,tension=.9,strings=.5), "crawl":dict(wind=.2,tension=1.,strings=.6), "home":dict(wind=.15,tension=.7,strings=.3),
 "reveal":dict(wind=.2,tension=1.3,strings=1.5,heart=1), "end":dict(wind=.3,tension=1.4,strings=1.8,heart=1),
}
