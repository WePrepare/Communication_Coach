"""What a communication round is made of: authored, fixed, and checked in code (rule 4).

Every listening and reading question has one answer, and an ``evidence`` quote that is an exact piece of its
passage, so a student is always shown where the answer was. Grammar items test written English where Indian and
international usage agree: nothing here marks an established Indian English form wrong ("I am having two brothers",
"I am working here since 2022", "today itself", "do the needful", "prepone"). Accent is never part of anything.

A round picks one passage, prompt and topic, and eight grammar items, choosing what this student has seen least.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Question:
    ask: str
    options: tuple[str, ...]
    answer: int                 # index into options
    evidence: str               # an exact piece of the passage


@dataclass(frozen=True)
class Passage:
    id: str
    title: str
    text: str
    questions: tuple[Question, ...]


@dataclass(frozen=True)
class GrammarItem:
    id: str
    kind: str                   # "pick": fill the blank (___) | "which": which sentence is correct
    text: str                   # the sentence with ___, or the instruction
    options: tuple[str, ...]
    answer: int
    rule: str                   # shown after answering, right or wrong


@dataclass(frozen=True)
class SpeakingPrompt:
    id: str
    text: str                   # has more than one part on purpose: each part is checked (parts.py)


@dataclass(frozen=True)
class Topic:
    id: str
    name: str
    opener: str                 # the partner's first line
    follow_ups: tuple[str, ...]  # the partner's lines when no model is available


@dataclass(frozen=True)
class Partner:
    persona: str                # an M06 cast id: M11 speaks in that voice, the face is that head
    name: str


Q = Question

LISTENING: tuple[Passage, ...] = (
    Passage("l_night_bus", "The night bus", (
        "Last month I was going home to Nagpur for Diwali. My train was at nine at night, and I left the hostel at "
        "eight, which should have been enough. But there was a road block near the station, and by the time the auto "
        "got me there, the train had left. I stood on the platform feeling stupid. A porter told me a private bus "
        "left at ten from the bus stand, so I took that instead. It was cold, and I could not sleep, so I called my "
        "sister and we talked for almost an hour. I reached home at six in the morning, tired but happy. Since then I "
        "leave two hours early for any train, even if it means waiting at the station with a book."),
        (Q("Why did the speaker miss the train?",
           ("She left the hostel too late", "A road block slowed her down", "The train left early"), 1,
           "there was a road block near the station"),
         Q("What did she do on the bus?", ("She slept", "She read a book", "She talked to her sister"), 2,
           "I called my sister and we talked for almost an hour"),
         Q("What does she do differently now?",
           ("She takes the bus instead", "She leaves two hours early for trains", "She travels only in the morning"),
           1, "I leave two hours early for any train"))),
    Passage("l_team_update", "A team update", (
        "Hi everyone, quick update on the client demo. They asked to move it, so it is now on Monday, not Thursday. "
        "That actually helps us. Priya will put the slides together, so please send her your part by Friday at noon. "
        "One more thing: the client said last time there were too many slides, so keep your part to two slides at "
        "most, and put the details in the notes instead. Rahul, you will run the live part of the demo, so please "
        "test it on the client's network on Saturday. If anything breaks, message the group rather than fixing it "
        "quietly. Thanks, and see you on Monday."),
        (Q("When is the demo now?", ("Thursday", "Saturday", "Monday"), 2, "it is now on Monday, not Thursday"),
         Q("By when should each person send their part?", ("Friday at noon", "Saturday", "Monday morning"), 0,
           "send her your part by Friday at noon"),
         Q("What did the client ask for last time?",
           ("A longer live demo", "Fewer slides", "More details on the slides"), 1,
           "there were too many slides"))),
    Passage("l_library", "A notice about the library", (
        "This is a notice for all students. From next Monday until the end of the exams, the central library will "
        "open at seven in the morning and close at midnight. After nine at night, you will need your college ID to "
        "enter, so please carry it. The second floor is for silent study only; phone calls must be taken on the "
        "stairs. The group discussion rooms can be booked online, for a maximum of two hours at a time. Please do "
        "not leave bags on chairs to keep a place: the staff will move them to the front desk after thirty minutes."),
        (Q("When does the library close during the exams?", ("At nine at night", "At eleven at night", "At midnight"),
           2, "close at midnight"),
         Q("What do you need after nine at night?", ("A booking", "Your college ID", "A library card and a pass"), 1,
           "you will need your college ID to enter"),
         Q("What happens to a bag left on a chair for a long time?",
           ("It is moved to the front desk", "It is thrown away", "Its owner is fined"), 0,
           "the staff will move them to the front desk after thirty minutes"))),
    Passage("l_cache", "Explaining a cache to a friend", (
        "Okay, think of it like this. You are studying at your desk, and every time you are thirsty you walk to the "
        "water cooler at the end of the corridor. That works, but it is slow. So you fill a bottle and keep it on "
        "your desk. Now most of the time you just reach for the bottle. That bottle is the cache, and the cooler is "
        "the main database. The catch is that the bottle can go stale. If someone changes the water in the cooler, "
        "your bottle does not know. So you have to decide how often to refill it, and that is really the hard part "
        "of caching."),
        (Q("In the example, what does the water cooler stand for?", ("The cache", "The main database", "The desk"), 1,
           "the cooler is the main database"),
         Q("Why keep a bottle on the desk?", ("To save walking to the cooler", "Because the cooler is broken",
                                              "To share water with friends"), 0,
           "most of the time you just reach for the bottle"),
         Q("What does the speaker call the hard part?", ("Finding a big enough bottle", "Deciding how often to refill",
                                                         "Walking down the corridor"), 1,
           "you have to decide how often to refill it"))),
    Passage("l_internship", "A first week at an internship", (
        "In my first week as an intern, my manager gave me a bug in the billing report. Some totals were off by a few "
        "rupees. I spent two full days on it alone because I did not want to look slow. On the third day I finally "
        "asked a senior developer, and she showed me how to read the server logs. We found the problem in twenty "
        "minutes: a rounding step was happening twice. Later my mentor told me something I still follow. He said, if "
        "you are stuck for more than an hour, ask. Nobody minds the question; they mind the two lost days."),
        (Q("What was wrong in the billing report?", ("Totals were off by a few rupees", "The report would not open",
                                                     "Names were spelled wrong"), 0,
           "Some totals were off by a few rupees"),
         Q("What caused the problem?", ("A missing log file", "A rounding step happening twice",
                                        "A slow server"), 1, "a rounding step was happening twice"),
         Q("What was the mentor's advice?", ("Never ask during the first week", "Ask if you are stuck for more than an "
                                             "hour", "Always read the logs first"), 1,
           "if you are stuck for more than an hour, ask"))),
    Passage("l_poha", "A recipe over the phone", (
        "So you want to make poha? It is easy. First, put the flakes in a strainer and rinse them under the tap, just "
        "for a few seconds. Do not soak them, or they turn into paste. Then heat oil in a pan, add mustard seeds, and "
        "when they start to pop, add curry leaves and the peanuts, because the peanuts take the longest. After that, "
        "the onions, and when they are soft, a little turmeric and salt. Now add the flakes and mix gently. Squeeze "
        "lemon only at the very end, after you switch off the gas, otherwise it can taste bitter."),
        (Q("What should you NOT do with the flakes?", ("Rinse them", "Soak them", "Put them in a strainer"), 1,
           "Do not soak them"),
         Q("Why do the peanuts go in early?", ("They take the longest", "They make the oil hot",
                                               "They stop the seeds popping"), 0, "the peanuts take the longest"),
         Q("When does the lemon go in?", ("With the onions", "Before the flakes", "After switching off the gas"), 2,
           "after you switch off the gas"))),
)

READING: tuple[Passage, ...] = (
    Passage("r_conversation", "Why good interviews feel like conversations", (
        "Many students prepare for interviews by memorising answers. They walk in with a list of ten questions and "
        "ten polished replies. Then the first question is slightly different from anything on the list, and the "
        "polish falls apart. Experienced interviewers rarely stick to a script. They ask one question, listen to the "
        "answer, and pick up a thread from it: a word you used, a project you mentioned, a decision you made. Their "
        "second question is built from your first answer.\n\n"
        "This is why listening matters as much as speaking. A candidate who notices that the interviewer asked two "
        "things, and answers both, sounds organised. A candidate who answers only the half they prepared sounds as "
        "if they were waiting for their turn to talk. The fix is not to memorise more, but to practise answering "
        "questions you have not seen, out loud, and to check afterwards whether you answered what was asked."),
        (Q("What usually goes wrong with memorised answers?",
           ("They are too short", "They fall apart when the question is a little different",
            "They take too long to say"), 1, "the polish falls apart"),
         Q("Where does an experienced interviewer's second question come from?",
           ("A fixed script", "Your first answer", "The job description"), 1,
           "Their second question is built from your first answer"),
         Q("What fix does the writer suggest?",
           ("Memorising more answers", "Practising unseen questions out loud", "Speaking more slowly"), 1,
           "practise answering questions you have not seen, out loud"))),
    Passage("r_mess", "A notice from the hostel mess committee", (
        "Dear residents,\n\nFrom 1 January, the mess will try a new way of planning the weekly menu. Every Sunday "
        "evening, a short form will be shared on the hostel group. You can vote for two dishes for the coming week, "
        "one for lunch and one for dinner. The three most popular choices for each meal will be added to the menu, as "
        "long as they fit the budget.\n\n"
        "Breakfast will not change, because the kitchen staff start at five in the morning and need a fixed plan. "
        "Special requests for medical diets should still go to the warden, not through the form.\n\n"
        "We will try this for one month. If fewer than half the residents vote in the first two weeks, we will go "
        "back to the old fixed menu.\n\nMess committee"),
        (Q("How many dishes can each resident vote for every week?", ("One", "Two", "Three"), 1,
           "You can vote for two dishes"),
         Q("Why will breakfast not change?",
           ("Residents did not ask for it", "The kitchen staff need a fixed plan", "It is outside the budget"), 1,
           "the kitchen staff start at five in the morning and need a fixed plan"),
         Q("When will the mess go back to the old menu?",
           ("If fewer than half the residents vote in the first two weeks", "After one week",
            "If the warden asks for it"), 0, "If fewer than half the residents vote in the first two weeks"))),
    Passage("r_index", "How a library finds a book in a second", (
        "Imagine a library with a million books and no catalogue. To find one title, a librarian would have to walk "
        "the shelves and read every spine. That is what a computer does when it searches data with no index: it "
        "checks every row.\n\n"
        "An index works like the card catalogue that libraries used to keep. The cards are sorted by title, so the "
        "librarian can jump straight to the right drawer, find the card, and read the shelf number. The library has "
        "to do extra work to keep this going. Every new book needs a new card, filed in the right place. So adding "
        "books becomes a little slower, while finding them becomes far faster.\n\n"
        "Databases make the same trade. An index speeds up reading, and costs a little on every write. That is why "
        "engineers do not index every column, only the ones people search by."),
        (Q("Without an index, how does a computer search?", ("It checks every row", "It guesses",
                                                             "It asks the user"), 0, "it checks every row"),
         Q("What does an index cost?", ("Nothing at all", "A little extra work on every write",
                                        "It makes searching slower"), 1, "costs a little on every write"),
         Q("Which columns do engineers index, according to the passage?",
           ("Every column", "Only the ones people search by", "Only new columns"), 1,
           "only the ones people search by"))),
    Passage("r_captain", "The captain's choice", (
        "The final was played on a cloudy morning. When Meenal won the toss, everyone in the team expected her to bat "
        "first, because that is what they had done all season. Instead, she chose to bowl. Some of her own players "
        "looked surprised.\n\n"
        "Her reasoning was simple. The ground had been covered all night, and the pitch was still damp. A damp pitch "
        "helps the ball move, which makes life hard for batters early in the day. By the afternoon, the sun would dry "
        "it out, and batting would be easier. She wanted her bowlers to have the hard pitch and her batters to have "
        "the easy one.\n\n"
        "The other team were bowled out for ninety-two. Meenal's team reached the target with eight overs to spare. "
        "After the match, she said the decision was not brave; it was only reading the conditions."),
        (Q("Why were some players surprised?", ("Meenal lost the toss", "She chose to bowl, not bat",
                                                "The match started late"), 1, "she chose to bowl"),
         Q("Why did Meenal want to bowl first?", ("The pitch was damp and would help her bowlers",
                                                  "Her batters were tired", "It was going to rain later"), 0,
           "A damp pitch helps the ball move"),
         Q("How did Meenal describe her decision afterwards?", ("Brave", "Lucky", "Reading the conditions"), 2,
           "it was only reading the conditions"))),
    Passage("r_remote", "One year of working from home", (
        "When I joined my first job, the whole team worked from home. A year later, I have mixed feelings. The good "
        "part is obvious: no two-hour commute, and I can cook my own lunch. I also learned to write clearer messages, "
        "because a confusing message can cost half a day when nobody is sitting next to you to ask.\n\n"
        "The hard part surprised me. As a junior, I did not know what I did not know. In an office I could have "
        "overheard seniors discussing problems and picked things up. At home, I only learned what I asked about. For "
        "the first three months, I asked too little.\n\n"
        "What helped was a fifteen-minute call with my lead every morning. It felt awkward at first. By the end of "
        "the year, it was the most useful part of my day."),
        (Q("What skill did the writer improve by working from home?", ("Cooking for guests", "Writing clear messages",
                                                                       "Public speaking"), 1,
           "I also learned to write clearer messages"),
         Q("What does the writer say they missed at home?",
           ("Overhearing seniors discuss problems", "Free lunch", "A quiet place to work"), 0,
           "I could have overheard seniors discussing problems"),
         Q("What helped the most?", ("A longer lunch break", "A daily call with the lead", "Going back to the office"),
           1, "a fifteen-minute call with my lead every morning"))),
)

GRAMMAR: tuple[GrammarItem, ...] = (
    GrammarItem("g_goes", "pick", "She ___ to college by bus every day.", ("go", "goes", "going"), 1,
                "With he, she or it, a present-tense verb takes -s: she goes."),
    GrammarItem("g_there_are", "pick", "There ___ three mistakes in this report.", ("is", "are"), 1,
                "The verb agrees with what comes after there: three mistakes are."),
    GrammarItem("g_did_send", "pick", "He did not ___ the email on time.", ("send", "sent"), 0,
                "After did or did not, use the base form: did not send."),
    GrammarItem("g_an_honest", "pick", "That was ___ honest answer.", ("a", "an"), 1,
                "A or an follows the sound, not the letter: honest starts with a vowel sound, so an honest."),
    GrammarItem("g_a_university", "pick", "She studies at ___ university in Pune.", ("a", "an"), 0,
                "University starts with a 'you' sound, a consonant sound, so a university."),
    GrammarItem("g_each_has", "pick", "Each of the students ___ a laptop.", ("has", "have"), 0,
                "Each is one at a time, so it takes a singular verb: each has."),
    GrammarItem("g_if_had", "pick", "If I ___ more time, I would learn a new language.", ("had", "have"), 0,
                "An imagined present uses the past form with would: if I had, I would."),
    GrammarItem("g_longer", "pick", "The meeting was ___ than I expected.", ("more longer", "longer"), 1,
                "Use -er or more, never both: longer, not more longer."),
    GrammarItem("g_its", "which", "Which sentence is correct?", ("Its a good plan.", "It's a good plan."), 1,
                "It's means it is. Its, without the apostrophe, means belonging to it."),
    GrammarItem("g_youre", "which", "Which sentence is correct?", ("Your welcome.", "You're welcome."), 1,
                "You're means you are. Your means belonging to you."),
    GrammarItem("g_will_be", "pick", "The results ___ announced tomorrow.", ("will", "will be"), 1,
                "Something done to the results needs be: will be announced."),
    GrammarItem("g_than", "pick", "He is better ___ me at chess.", ("then", "than"), 1,
                "Than compares; then is about time."),
    GrammarItem("g_could_have", "pick", "I could ___ finished it faster.", ("of", "have"), 1,
                "Could have, often said as could've; never could of."),
    GrammarItem("g_list_is", "pick", "The list of tasks ___ on the board.", ("is", "are"), 0,
                "The subject is the list, one list, so is. Tasks is inside 'of tasks'."),
    GrammarItem("g_everyone", "pick", "Everyone ___ their own lunch on Fridays.", ("brings", "bring"), 0,
                "Everyone takes a singular verb: everyone brings."),
    GrammarItem("g_and_me", "pick", "The coach gave the forms to my friend and ___.", ("I", "me"), 1,
                "After to, use me. Take away 'my friend and': gave the forms to me."),
    GrammarItem("g_best", "pick", "This is the ___ answer of all.", ("most best", "best"), 1,
                "Best already means most good, so most best repeats it."),
    GrammarItem("g_one_of", "pick", "One of my friends ___ in Chennai.", ("lives", "live"), 0,
                "The subject is one, so lives. Friends is inside 'of my friends'."),
    GrammarItem("g_had_left", "pick", "By the time we reached the station, the train ___ left.", ("had", "has"), 0,
                "For something finished before another past moment, use had: had left."),
    GrammarItem("g_hearing", "pick", "I look forward to ___ from you.", ("hear", "hearing"), 1,
                "In look forward to, to is a preposition, so the verb takes -ing: look forward to hearing."),
    GrammarItem("g_number_has", "pick", "The number of applicants ___ grown this year.", ("has", "have"), 0,
                "The number of ... is one number: the number has grown."),
    GrammarItem("g_maths_is", "pick", "Mathematics ___ my favourite subject.", ("is", "are"), 0,
                "Mathematics, physics and economics are single subjects: mathematics is."),
    GrammarItem("g_forgot", "pick", "He ___ his phone at home yesterday.", ("forget", "forgot"), 1,
                "Yesterday is finished time: the past form, forgot."),
    GrammarItem("g_did_pass", "pick", "Did she ___ the test?", ("pass", "passed"), 0,
                "After did, use the base form: did she pass."),
    GrammarItem("g_an_hour", "pick", "The bus comes once ___ hour.", ("a", "an"), 1,
                "Hour starts with a vowel sound (the h is silent), so an hour."),
    GrammarItem("g_doesnt", "which", "Which sentence is correct?", ("He don't like tea.", "He doesn't like tea."), 1,
                "With he, she or it: doesn't, not don't."),
    GrammarItem("g_they_were", "which", "Which sentence is correct?",
                ("They was late for the class.", "They were late for the class."), 1,
                "They takes were in the past: they were."),
    GrammarItem("g_a_lot", "which", "Which sentence is correct?", ("I learned alot.", "I learned a lot."), 1,
                "A lot is two words."),
    GrammarItem("g_rather_than", "pick", "I would rather walk ___ wait for the bus.", ("then", "than"), 1,
                "Rather ... than compares two choices."),
    GrammarItem("g_their_there", "which", "Which sentence is correct?",
                ("Their is a problem with the code.", "There is a problem with the code."), 1,
                "There is says something exists; their means belonging to them."),
    GrammarItem("g_neither_nor", "pick", "Neither the manager nor the intern ___ the answer.", ("knows", "know"), 0,
                "With neither ... nor, the verb agrees with the nearer one: the intern knows."),
    GrammarItem("g_was_given", "pick", "The award ___ to her last week.", ("was given", "gave"), 0,
                "The award did not give anything: it was given."),
)

SPEAKING: tuple[SpeakingPrompt, ...] = (
    SpeakingPrompt("s_skill", "Talk about a skill you taught yourself. How did you learn it, and what would you do "
                              "differently if you started again?"),
    SpeakingPrompt("s_place", "Describe a place where you can think clearly. What is it like, and why does it work for "
                              "you?"),
    SpeakingPrompt("s_mistake", "Tell me about a small mistake you made recently. What happened, and what did you "
                                "learn from it?"),
    SpeakingPrompt("s_app", "Pick an app you use every day. What do you use it for, and what is one thing you would "
                            "change about it?"),
    SpeakingPrompt("s_teacher", "Describe a teacher who made a difference to you. What did they do, and how did it "
                                "change the way you study?"),
    SpeakingPrompt("s_city", "Describe your home town to someone who has never been there. What should they see, and "
                             "when is the best time to visit?"),
    SpeakingPrompt("s_choice", "Tell me about a choice you made between two good options. What were they, and why "
                               "did you pick the one you did?"),
    SpeakingPrompt("s_team", "Describe a time you worked in a group that did not get along at first. What went wrong, "
                             "and what did you do about it?"),
    SpeakingPrompt("s_book", "Talk about a book, film or series you would recommend. What is it about, and who would "
                             "enjoy it?"),
    SpeakingPrompt("s_morning", "Describe your ideal morning. What do you do, and why does it set up your day?"),
    SpeakingPrompt("s_proud", "Tell me about something you made that you are proud of. What was hard about it, and "
                              "what would you add next?"),
    SpeakingPrompt("s_explain", "Explain something you know well to someone who knows nothing about it. What is it, "
                                "and why should they care?"),
)

GENERIC_FOLLOW_UPS: tuple[str, ...] = (
    "That's interesting. What do you like most about it?",
    "How did you first get into that?",
    "Can you tell me about one particular time?",
    "Is there anything about it you would change?",
    "Would you recommend it to a friend? Why?",
)

TOPICS: tuple[Topic, ...] = (
    Topic("t_food", "food", "Let's start easy. What's a dish you could eat every week and never get bored of?",
          ("Who makes it best: you, your family, or a place you go to?", "Have you ever tried cooking it yourself?")),
    Topic("t_film", "films and series", "Seen anything good lately? A film or a series, anything at all.",
          ("What made it stand out for you?", "Would you watch it again, or once was enough?")),
    Topic("t_cricket", "sport", "Do you follow any sport, or play one? Cricket, football, anything.",
          ("What do you enjoy more, watching it or playing it?", "Is there a match you still remember clearly?")),
    Topic("t_travel", "travel", "If you could take a trip next month, anywhere in India, where would you go?",
          ("What would you want to do first when you got there?", "Would you go alone or with friends?")),
    Topic("t_hostel", "college life", "What's one thing about college life nobody warned you about?",
          ("Was it a good surprise or a bad one?", "What would you tell a first-year about it?")),
    Topic("t_festival", "festivals", "Which festival do you look forward to the most, and how do you usually spend it?",
          ("Is there a food or a tradition you connect with it?", "Has the way you celebrate changed over the years?")),
    Topic("t_music", "music", "What kind of music have you been listening to these days?",
          ("Do you listen while you work, or does it distract you?", "Is there a song that takes you back to a "
                                                                    "particular time?")),
    Topic("t_phone", "technology", "Be honest, how much time do you spend on your phone in a day?",
          ("Which app takes most of it?", "Have you ever tried cutting down? How did it go?")),
    Topic("t_weekend", "weekends", "What does a good weekend look like for you?",
          ("Do you plan it, or just see how it goes?", "What was the best weekend you've had this year?")),
    Topic("t_hometown", "home town", "Where's home for you? Tell me a bit about it.",
          ("What do you miss most when you're away?", "Has it changed much since you were a kid?")),
    Topic("t_hobby", "hobbies", "Outside of studies, what do you do just for fun?",
          ("How did you get started with it?", "Do you do it alone or with other people?")),
    Topic("t_friends", "friends", "How did you meet your closest friend?",
          ("What do you two usually end up talking about?", "What's something you've done together that you still "
                                                              "laugh about?")),
    Topic("t_learning", "learning", "Is there something you've wanted to learn for a while but haven't started yet?",
          ("What's stopped you so far?", "How would you go about learning it?")),
    Topic("t_books", "books", "Do you read much? Books, comics, articles, anything counts.",
          ("What's the last thing you read that you'd recommend?", "Do you prefer paper or a screen?")),
    Topic("t_future", "the next five years", "Where do you see yourself living in five years? Same city, or "
                                             "somewhere new?",
          ("What draws you to that?", "What would make you change your mind?")),
    Topic("t_morning", "routines", "Are you a morning person or a night person?",
          ("Has that always been true, or did college change it?", "What does your best working hour look like?")),
)

#: Who the student talks to: people from the interview cast (M06 personas), so M11 has their voice and face.
PARTNERS: tuple[Partner, ...] = (
    Partner("friendly_recruiter", "Meera"),
    Partner("hr_deepak", "Deepak"),
    Partner("hr_ritu", "Ritu"),
    Partner("hr_nisha", "Nisha"),
)

GRAMMAR_PER_ROUND = 8
SPEAKING_LIMIT_S = 90
CONVERSATION_REPLIES = 6        # the partner closes after this many replies from the student

BY_ID: dict[str, object] = {x.id: x for x in (*LISTENING, *READING, *GRAMMAR, *SPEAKING, *TOPICS)}
