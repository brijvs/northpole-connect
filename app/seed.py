# -*- coding: utf-8 -*-
"""
Starter content for North Pole Connect.

Everything here is copied into the database on first run and is editable
afterwards from the Elf Control page -- nothing in this file is fixed.

Placeholders, filled in from whoever the household actually adds:
    {kids}   every child, e.g. "Amara and Theo"
    {big}    the oldest "big kid"      (falls back to {kids})
    {little} the youngest "little kid" (falls back to {kids})
    {elves}  every elf, e.g. "Elfie and Jingle"
    {elf1}   the first elf             (falls back to {elves})
    {elf2}   the second elf            (falls back to {elf1})
"""

STAGES = [
    ("Design Approved",      "📐"),
    ("In the Workshop",      "🔨"),
    ("Painting Bay",         "🎨"),
    ("Quality Check",        "🔍"),
    ("Wrapping Department",  "🎀"),
    ("Loaded on the Sleigh", "🛷"),
]

# Parcels created for each new child: (codename, emoji, starting stage)
STARTER_PARCELS = [
    ("Parcel {n}-A",     "📦", 2),
    ("Item CLASSIFIED",  "🎁", 1),
    ("The Big One",      "🌟", 0),
]

DEFAULT_ELVES = [("Elfie", "🧝‍♀️"), ("Jingle", "🧝")]

CHILD_COLOURS = ["#ff5a5a", "#4fc3f7", "#ffd56b", "#9d7bff", "#5cdd8b", "#ff8fcf"]
CHILD_EMOJI   = ["🦌", "🐧", "⛄", "🦊", "🐻", "🦉"]

# (advent day, subject, body)
SANTA_MESSAGES = [
    (1,  "The List is Open",
     "Ho ho ho! The Big List has been opened for the year and I can confirm that {kids} "
     "are on it. {elves} have been assigned to your house and will be reporting in every single "
     "day. Be kind to each other. That is the whole secret."),
    (2,  "Elves Deployed",
     "{elves} arrived safely last night after a very bumpy flight. {elf2} dropped a hat somewhere "
     "on the way. If you find a very small hat, it belongs to an elf."),
    (3,  "A Note About Listening",
     "The elves tell me that listening the FIRST time is worth double points this year. I do not "
     "make the rules. Actually, I do make the rules. But still."),
    (4,  "Reindeer Training Update",
     "Rudolph has been practising take-offs all week. Blitzen ate an entire bucket of carrots "
     "meant for the whole team and is in a bit of trouble. Sound familiar?"),
    (5,  "Workshop Running Hot",
     "The workshop is at full tilt. I had a look at the parcels marked for your house this "
     "morning and I permitted myself a small smile. That is all I am saying."),
    (6,  "Tidy Rooms Spotted",
     "{elf1} filed a report about a tidy bedroom floor. I want you to know these reports do not "
     "go in a drawer. I read every one of them, usually with a mince pie."),
    (7,  "One Week In",
     "Seven days of December done. Mrs Claus asked me how the file for your house was looking and "
     "I told her it was looking rather good. She said not to tell you. Do not tell her I told you."),
    (8,  "An Elf Has Been Silly",
     "{elf2} attempted to toboggan down your stairs on a biscuit tin. The elf is fine. The biscuit "
     "tin is not. I have sent a reminder about being the sensible one."),
    (9,  "A Word on Bedtime",
     "Here is a North Pole secret: elves cannot write their nightly report until the children are "
     "asleep. Every minute you stay awake is a minute {elf1} has to stand on a shelf doing nothing."),
    (10, "Halfway to Christmas Eve",
     "We are halfway through Advent. The sleigh has had its first service and the runners have "
     "been polished. I hear there has been some helping with the tidying up. Good."),
    (11, "The Kindness Department",
     "My busiest department is not toys. It is Kindness Monitoring. They sent me a note about "
     "your house this week. It was a good note."),
    (12, "Snow Report",
     "Heavy snow at the Pole today, which is excellent news for sleigh testing and terrible news "
     "for the elves' football match. {elf1} scored anyway, and says it counts."),
    (13, "When Nobody Is Watching",
     "The thing I notice most, over all these years, is how children treat each other when they "
     "think nobody is watching. Somebody is always watching. Usually {elf2}."),
    (14, "Quality Control",
     "Two parcels for your house passed Quality Check today. One did not, and has gone back to "
     "the Painting Bay. We do not send out anything that is not right."),
    (15, "Ten Days to Go",
     "Ten days. The elves have started singing, which they do every year at this point and which "
     "I have learned to live with. Keep up the good work, {kids}."),
    (16, "Helping Hands",
     "The elves log every time somebody helps without being asked. Not when they are told to "
     "help. When they just... help. Those entries are worth the most."),
    (17, "Sleigh Loading Begins",
     "Loading has officially started. Your parcels are not on yet, but they are in the queue and "
     "moving up. Everything depends on the final week."),
    (18, "A Message for {little}",
     "{little}! {elf1} says you have been very good at bath time, and that you have been "
     "practising being gentle. Keep going. Small people can do very big things."),
    (19, "A Message for {big}",
     "{big}, you are old enough now to be a real help, and {elf2} tells me you have been looking "
     "after the others. That matters more than anything on your list."),
    (20, "Five Days",
     "Five days. The reindeer are on their special feed. I am on my special feed too, which is "
     "mince pies, and Mrs Claus has opinions about it."),
    (21, "The Longest Night",
     "The shortest day of the year. At the Pole it is dark all day, so we light every lantern we "
     "own. Somewhere in all that light there is one for your house."),
    (22, "Final Checks",
     "Three days. Every parcel is being checked one last time. {elves} have filed their final "
     "reports and I am reading them tonight by the fire."),
    (23, "Almost",
     "Tomorrow night I fly. The elves have packed me enough sandwiches for a trip four times as "
     "long. They worry. Get a good sleep tomorrow. A really good one."),
    (24, "Tonight",
     "Tonight is the night. The sleigh is loaded, the reindeer are ready and your house is on my "
     "route. {elves} will fly home with me. They will miss you. Be asleep. I mean it!"),
    (25, "Merry Christmas",
     "I came. I ate the mince pie, and the carrot, and I left everything exactly where it ought "
     "to be. {kids}, you were a credit to your family this December. Merry Christmas. "
     "See you next year. Ho ho ho."),
]

# (day, icon, big-kid wording, little-kid wording -- about three words)
CHALLENGES = [
    (1,  "👋", "Say good morning to everyone in the house before you say anything else.", "Say good morning"),
    (2,  "🧦", "Put every single thing on your bedroom floor where it actually belongs.",  "Tidy your floor"),
    (3,  "🫂", "Give somebody in your family a compliment, and mean it.",                  "Give a hug"),
    (4,  "🍽️", "Clear the table after dinner without being asked.",                       "Help at dinner"),
    (5,  "📚", "Read a story out loud to somebody.",                                       "Listen to story"),
    (6,  "🪥", "Brush your teeth properly for two whole minutes. The elves are timing you.","Brush your teeth"),
    (7,  "☎️", "Ring or message a grandparent and tell them something about your day.",    "Say hello Grandma"),
    (8,  "🧹", "Find one job nobody has asked you to do, and do it.",                       "Help tidy up"),
    (9,  "😴", "Get into bed at bedtime on the FIRST asking. No negotiating.",             "Go to bed nicely"),
    (10, "🎨", "Draw a picture for {elves} and leave it where they can find it.",          "Draw a picture"),
    (11, "🙏", "Say thank you to somebody properly, looking at them.",                      "Say thank you"),
    (12, "🧸", "Choose one toy you have grown out of to give to another child.",           "Share a toy"),
    (13, "🎵", "Learn the words to a Christmas song and sing it at the top of your voice.","Sing a song"),
    (14, "🛁", "Get in the bath without a single complaint.",                               "Happy bath time"),
    (15, "🤐", "Let somebody else finish their whole sentence today. Every time.",          "Listen carefully"),
    (16, "🍪", "Help make or decorate something to eat.",                                   "Help make cookies"),
    (17, "🧼", "Wash your hands before every meal today without a reminder.",               "Wash your hands"),
    (18, "💌", "Write or draw a card for somebody outside the family.",                     "Make a card"),
    (19, "🚶", "Go outside and find five Christmassy things on a walk.",                    "Go for walk"),
    (20, "🤝", "Settle an argument without anyone shouting.",                               "Be kind today"),
    (21, "🕯️", "Help light up the house. Lights on, curtains drawn, cosy.",                "Help with lights"),
    (22, "🎁", "Help wrap something for somebody else.",                                    "Help wrap presents"),
    (23, "🥕", "Get the carrot and the mince pie ready for tomorrow night.",                "Get carrot ready"),
    (24, "🌟", "Be asleep. That is the whole challenge. Good luck.",                         "Go to sleep"),
]

PICTURE_NOTES = [
    ("❤️", "I love you Santa"),
    ("🎄", "I like the Christmas tree"),
    ("🎁", "I would like a present please"),
    ("🦌", "Say hello to the reindeer"),
    ("🍪", "I will leave you a biscuit"),
    ("⛄", "I want to play in the snow"),
    ("🚂", "I like trains"),
    ("🐧", "I am being good"),
]
