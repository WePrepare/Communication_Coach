"""What a communication round is made of: authored, fixed, and checked in code (rule 4).

Every listening and reading question has one answer, and an ``evidence`` quote that is an exact piece of its
passage, so a student is always shown where the answer was. Grammar items test written English where Indian and
international usage agree: nothing here marks an established Indian English form wrong ("I am having two brothers",
"I am working here since 2022", "today itself", "do the needful", "prepone"). Accent is never part of anything.

The level is a placement or CAT verbal section, a step simpler: students in their second to final year and beyond.
A round picks one passage, prompt and topic, and ten grammar items of mixed kinds, choosing what this student has
seen least.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Question:
    ask: str
    options: tuple[str, ...]
    answer: int                 # index into options
    evidence: str               # an exact piece of the passage
    #: What the question tests: detail | main_idea | inference | vocabulary | attitude | purpose | application.
    #: The walkthrough gives a way to catch each kind next time.
    kind: str = "detail"
    why: str = ""               # how the evidence leads to the answer; shown when it was missed


@dataclass(frozen=True)
class Passage:
    id: str
    title: str
    text: str
    questions: tuple[Question, ...]


@dataclass(frozen=True)
class GrammarItem:
    id: str
    kind: str                   # error | correction | pick | which (see GRAMMAR)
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

#: The first reading passages (2026-12-21 morning), too short for a placement-level test. Kept so a round made with
#: them can still be shown; never picked for a new round.
RETIRED_READING: tuple[Passage, ...] = (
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

#: The first grammar items, at school level. Kept for rounds made with them; never picked.
RETIRED_GRAMMAR: tuple[GrammarItem, ...] = (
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

#: Reading at the level of a placement or CAT verbal section, a step simpler: about 450-500 words a passage, five
#: questions (the main idea, a detail, an inference, a meaning in context, the writer's attitude or purpose), four
#: options each. Every answer quotes the line it rests on, and ``why`` says how the line leads to it.
READING: tuple[Passage, ...] = (
    Passage("rc_kirana", "The kirana store's quiet advantage", (
        "Every few years, someone predicts the end of the neighbourhood kirana store. First it was the "
        "supermarket, then the shopping mall, and now the app that delivers groceries in ten minutes. Yet in "
        "many Indian towns the small store on the corner is still open, often run by the same family that ran "
        "it twenty years ago. Its survival is less of a mystery than it seems, because the store was never "
        "really competing on the things its rivals do best.\n"
        "\n"
        "A supermarket often wins on range and on price for large baskets. An app often wins on convenience for "
        "people who plan ahead and pay by phone. The kirana store wins on something harder to copy: it knows "
        "its customers. The owner knows which household buys milk at six every morning, which student is short "
        "of money at the end of the month, and which elderly customer cannot carry a heavy bag up the stairs. "
        "This knowledge lets the store do things a standard checkout may not offer. It gives small amounts of "
        "credit without paperwork, recorded in a notebook and settled when the salary arrives. It arranges for "
        "the bag to be delivered upstairs. It keeps a brand of soap in stock because three families ask for it.\n"
        "\n"
        "Credit is the part outsiders tend to underestimate. For a family whose income arrives in uneven "
        "pieces, a store that lets them pay later is not a convenience but a cushion. Losing that cushion to "
        "save a few rupees on a discount would be a poor trade, for a family relying on that credit. The "
        "relationship also works in the other direction: the owner extends credit because the customer has been "
        "coming for years, and the customer keeps coming partly because of the credit.\n"
        "\n"
        "There is also the matter of speed in the smallest sense. A customer who needs one onion, a single "
        "sachet of shampoo or a candle during a power cut may prefer not to open an app, wait for a minimum "
        "order and pay a delivery fee. The kirana store sells in the quantities people actually need, at the "
        "moment they need them, and it is usually a two-minute walk away. These sales are tiny, but there are "
        "many of them, and together they keep the store at the centre of the street's daily life.\n"
        "\n"
        "None of this means the store is safe. Its margins are thin, its rent rises with the neighbourhood, and "
        "the owner's children may not want to sit behind the counter for twelve hours a day. Many stores have "
        "adapted by doing what their rivals do: taking orders on messaging apps, accepting digital payments and "
        "listing themselves on delivery platforms. The ones that struggle are often not those that refused new "
        "technology, but those that forgot what made them useful in the first place and tried to compete only "
        "on price.\n"
        "\n"
        "The lesson reaches beyond groceries. When a large, efficient competitor arrives, a small business "
        "rarely survives by becoming a smaller copy of it. It survives by being very good at what the large one "
        "cannot do, and by being honest about which of its habits are strengths and which are only habits."),
        (Q("Which of the following best states the main point of the passage?",
           ("Kirana stores are bound to disappear as delivery apps grow.",
            "Customer knowledge and informal credit can help a kirana store compete with larger rivals.",
            "Supermarkets offer better prices than kirana stores on every kind of purchase.",
            "Small businesses should copy the methods of large competitors as quickly as possible."), 1,
           "The kirana store wins on something harder to copy: it knows its customers.", "main_idea",
           "Knowing particular households lets the owner offer credit and small services. The conclusion explains "
           "why copying a larger rival on price alone misses this advantage."),
         Q("According to the passage, how is the store's credit recorded?",
           ("Through a banking app", "In a notebook", "On printed receipts", "It is not recorded at all"), 1,
           "recorded in a notebook", "detail", "It is stated in the second paragraph."),
         Q("Why does the writer call credit 'a cushion' rather than 'a convenience'?",
           ("Because the store charges no interest on it.",
            "Because, for families with uneven income, it protects them from running short, which matters more than "
            "a small discount.",
            "Because the owner gives it to every customer who asks.",
            "Because it makes shopping faster."), 1,
           "For a family whose income arrives in uneven pieces, a store that lets them pay later is not a "
           "convenience but a cushion.", "inference",
           "A cushion softens a fall. The sentence ties credit to income that arrives unevenly, and the next one says "
           "giving it up to save a few rupees would be a poor trade."),
         Q("Which of these stores is the passage most likely to see as at risk?",
           ("One that takes orders on messaging apps.",
            "One that accepts digital payments.",
            "One that drops credit and home delivery so it can match the apps' prices.",
            "One that stocks a particular soap for a few families."), 2,
           "those that forgot what made them useful in the first place and tried to compete only on price",
           "application",
           "The store that abandons useful services to compete only on price fits the warning. Taking digital "
           "orders or payments can coexist with personal service."),
         Q("In the last sentence, the writer sets 'strengths' against 'only habits'. What does 'only habits' mean "
           "here?",
           ("Things the store keeps doing because it always has, not because customers value them.",
            "Rules the government requires every store to follow.",
            "The owner's personal routines outside work.",
            "Skills that took the owner many years to learn."), 0,
           "which of its habits are strengths and which are only habits", "vocabulary",
           "The contrast is between routines that still help customers and those kept simply because they are "
           "familiar."))),
    Passage("rc_planning", "Why plans can run late", (
        "Ask a group of students how long their final-year project will take, and many may give an answer that "
        "turns out to be too short. Ask them again a month before the deadline, and many will still be "
        "optimistic. This is not because students are careless. Experienced engineers, builders and governments "
        "make the same mistake, and psychologists have a name for it: the planning fallacy.\n"
        "\n"
        "The error has a simple cause. When we estimate a task, we picture ourselves doing it. We imagine the "
        "steps in order, each one going roughly as intended, and we add up the time. What we do not picture are "
        "the interruptions: the library that is closed, the teammate who falls ill, the bug that takes three "
        "days to find. Each of these is unlikely on its own, so none of them makes it into the plan. But across "
        "a long project, it is almost certain that some of them will happen. The plan describes the best case "
        "and calls it the expected case.\n"
        "\n"
        "Curiously, people can be better at predicting how long other people's projects will take. When we look "
        "at someone else's plan, we do not share their detailed picture of how it will go, so we fall back on a "
        "plainer question: how long do projects like this usually take? That question, it turns out, gives far "
        "better answers. Researchers sometimes call this taking the 'outside view', as opposed to the 'inside "
        "view' we take of our own work.\n"
        "\n"
        "The same gap shows up in groups. A team that discusses its plan together often becomes more confident, "
        "not less, because each member's optimistic picture supports the others. Doubts are awkward to raise "
        "once a deadline has been announced, and the person who points out a likely delay can be seen as "
        "negative rather than realistic. For this reason some teams ask one member to argue, on purpose, for "
        "everything that could go wrong, so that the delays are discussed before they arrive instead of after.\n"
        "\n"
        "The practical advice follows naturally. Before trusting your own estimate, find out how long similar "
        "tasks have taken in the past, for you or for others, and start from that figure rather than from your "
        "picture of the steps. Then adjust for what is genuinely different about this case. Breaking a task "
        "into smaller pieces also helps, but only if each piece is estimated honestly; a plan made of twenty "
        "optimistic pieces is still optimistic.\n"
        "\n"
        "It is worth adding that optimism is not all bad. A team that saw every possible delay in advance might "
        "never start at all, and some ambitious work has been done precisely because its makers underestimated "
        "how hard it would be. The aim is not to stop hoping, but to stop letting hope write the timetable. A "
        "deadline set from the outside view can still be met with enthusiasm; it is simply more likely to be "
        "met."),
        (Q("What is the passage mainly about?",
           ("Why students plan worse than experienced professionals.",
            "Why people's estimates of their own tasks tend to be too short, and how to make better ones.",
            "Why optimism should be kept out of all work.",
            "How to break a project into twenty pieces."), 1,
           "Before trusting your own estimate, find out how long similar tasks have taken in the past, for you or "
           "for others, and start from that figure", "main_idea",
           "The imagined sequence leaves out delays, so estimates run short. The remedy starts with the actual "
           "duration of comparable tasks."),
         Q("According to the passage, why do interruptions not make it into a plan?",
           ("Each of them is unlikely on its own.", "Teammates forget to mention them.",
            "They are hard to measure in days.", "Teachers do not allow them in a plan."), 0,
           "Each of these is unlikely on its own, so none of them makes it into the plan.", "detail",
           "It is stated in the second paragraph."),
         Q("Why might a colleague unfamiliar with a project sometimes estimate its duration more accurately than "
           "its owner?",
           ("They care less about how the project turns out.",
            "They lack a detailed picture of how it will go, so they ask how long similar projects usually take.",
            "They usually have more experience than the project's owner.",
            "They are naturally pessimistic about others."), 1,
           "we do not share their detailed picture of how it will go, so we fall back on a plainer question: how "
           "long do projects like this usually take?",
           "inference",
           "Without the inside picture, the outsider asks the plainer question about similar projects, and the "
           "passage says that question gives far better answers."),
         Q("A student estimates that building a website will take two weeks. Following the passage's advice, what "
           "should she do first?",
           ("List every step and add up the hours carefully.",
            "Find out how long similar websites took her or her friends, and start from that.",
            "Set the deadline a little earlier to stay motivated.",
            "Wait until she has foreseen every possible delay."), 1,
           "find out how long similar tasks have taken in the past, for you or for others, and start from that figure",
           "application",
           "Listing the steps is the 'inside view' the passage warns about, and waiting to foresee every delay is "
           "what the last paragraph says would stop a team from starting."),
         Q("What is the writer's attitude to optimism in the last paragraph?",
           ("It is harmful and should be removed from planning.",
            "It can help people start ambitious work, but should not set the timetable.",
            "It is the main reason projects succeed.",
            "Only students suffer from it."), 1,
           "The aim is not to stop hoping, but to stop letting hope write the timetable.", "attitude",
           "The writer defends optimism ('not all bad') and limits it in one sentence: hope may stay, but it should "
           "not write the timetable."))),
    Passage("rc_maps", "What a good map leaves out", (
        "A map of a city's metro shows lines in bright colours meeting at neat angles, with stations spaced "
        "evenly along them. Anyone who has walked between two stations knows the map is not 'accurate'. Some "
        "stations that look close are far apart; a line drawn straight may curve through half the city. Yet the "
        "map is extremely useful, and it is useful because of what it leaves out, not in spite of it.\n"
        "\n"
        "A traveller on the metro needs to answer a few questions: which line am I on, where do I change, and "
        "how many stops are left? The distances between stations hardly matter, and neither do the streets "
        "above. A map that showed every road and every bend would answer those questions more slowly, because "
        "the useful information would be buried in detail. The designer's real skill lies in deciding what to "
        "throw away.\n"
        "\n"
        "This idea reaches well beyond maps. A model in science or engineering is a kind of map: it keeps the "
        "features that matter for one purpose and drops the rest. An engineer estimating the load on a bridge "
        "may treat a moving truck as a single weight at a single point, ignoring its tyres, its driver and its "
        "colour. That is not laziness. For the question being asked, those details may make little difference, "
        "and leaving them out makes the important part easier to see and to calculate.\n"
        "\n"
        "Every field has its own version of the metro map. An economist describes a market with a few curves "
        "that ignore the moods of individual buyers. A doctor reads a blood test that compresses a complicated "
        "body into a handful of numbers. A software engineer draws boxes and arrows that leave out almost "
        "everything the code actually does. None of these is a failure of honesty. Each is a deliberate choice "
        "about what to keep, made so that a particular decision can be taken quickly and well.\n"
        "\n"
        "The danger comes when a map is used for a purpose it was not made for. The metro map is excellent for "
        "planning a journey by train and poor for deciding whether to walk instead, because it hides the very "
        "distances a walker needs. In the same way, a model that works well in ordinary conditions can mislead "
        "badly in unusual ones, when a detail that was safely ignored starts to matter. A model of the truck’s "
        "weight alone may suit one calculation but miss the horizontal forces when the truck brakes hard on a "
        "wet road.\n"
        "\n"
        "So the useful question about any map or model is not 'Is it true?', since none of them is completely "
        "true. The useful question is 'What was it made for, and what did its makers decide to leave out?' A "
        "student who learns to ask that question will read graphs, reports and forecasts more wisely, and will "
        "be less surprised when a simple picture of the world turns out to be simple."),
        (Q("Which statement best captures the central idea of the passage?",
           ("Metro maps should be redrawn to show real distances.",
            "A map or model simplifies for a purpose and can mislead when put to another use.",
            "Engineers are careless when they simplify a problem.",
            "Scientific models are always more accurate than maps."), 1,
           "A model in science or engineering is a kind of map: it keeps the features that matter for one purpose "
           "and drops the rest.", "main_idea",
           "The first paragraph says the leaving out is the point, the third extends it to models, and the fourth "
           "gives the danger. No option but this one covers all three."),
         Q("According to the passage, what does a metro traveller NOT need from the map?",
           ("Where to change lines", "How many stops are left", "The distances between stations",
            "Which line they are on"), 2,
           "The distances between stations hardly matter", "detail",
           "The other three are the traveller's own questions in the second paragraph."),
         Q("Why does the writer mention the truck that 'brakes hard on a wet road'?",
           ("To show that bridges are unsafe.",
            "To show that a detail safely ignored in ordinary conditions can start to matter in unusual ones.",
            "To criticise the bridge engineer.",
            "To explain how brakes work."), 1,
           "A model of the truck’s weight alone may suit one calculation but miss the horizontal forces when the "
           "truck brakes hard on a wet road.", "purpose",
           "Braking introduces forces that a calculation based only on weight leaves out. The example illustrates "
           "the limits of a simplification."),
         Q("Two pairs of stations are each one stop apart on the diagram. What follows about comparing the walking "
           "distances?",
           ("The metro map is the best tool for this.",
            "Their equal spacing on the diagram does not establish equal walking distances.",
            "Counting the stops shows both walks take the same time.",
            "Both walks must be shorter than the train journeys."), 1,
           "Some stations that look close are far apart",
           "inference",
           "The diagram preserves the sequence of stops while distorting physical distances. Equal stop counts "
           "need not imply equal distances."),
         Q("Which of these would the writer most likely agree with?",
           ("A forecast is worthless because it simplifies the economy.",
            "Before trusting a graph, ask what it was made to show and what it leaves out.",
            "The best model is always the one with the most detail.",
            "Maps are true, and models are not."), 1,
           "What was it made for, and what did its makers decide to leave out?", "attitude",
           "The last paragraph says no map or model is completely true, so 'worthless' and 'true' both miss; the "
           "second paragraph says more detail can make a map worse."))),
    Passage("rc_boredom", "The case for being bored", (
        "Most of us now carry a device that makes boredom optional. In a queue, on a bus, or during the two "
        "minutes before a class begins, there is always something to scroll. It seems like a small mercy. "
        "Boredom is unpleasant, and few people would choose it. But there is a growing view that by escaping "
        "every empty moment we lose something we did not know we were using.\n"
        "\n"
        "Boredom is not the same as rest. It is a restless state: the mind is awake, looking for something to "
        "do, and finding nothing in front of it. Faced with that, the mind tends to turn inward. It replays a "
        "conversation, rehearses a plan, wonders about a problem left unsolved. Many people report that their "
        "best ideas arrive at exactly such moments, in the shower, on a long walk, or while waiting for a "
        "delayed train, rather than at the desk where they were trying hard to think.\n"
        "\n"
        "There is a plain explanation for this. Focused work narrows attention to the task in hand, which is "
        "exactly what we want when solving a known problem. But new ideas often come from connecting things "
        "that do not obviously belong together, and wandering attention may help those connections form. A mind "
        "that is constantly fed with short pieces of content may get little chance to wander very far. It moves "
        "from one small stimulus to the next, always occupied and rarely reflective.\n"
        "\n"
        "Children are an interesting example. Parents often notice that a child who complains of having nothing "
        "to do will, if left alone long enough, invent a game, build something out of boxes or start a long and "
        "complicated story. The complaint comes first and the invention later; the boredom seems to be the "
        "pressure that produces it. When every pause is filled for them, children may still be happy, but they "
        "get fewer chances to discover what they would have made up on their own.\n"
        "\n"
        "This does not mean that phones are the enemy or that every spare minute should be spent staring at a "
        "wall. Reading, music and conversation can all be valuable ways to fill time. The difference lies in "
        "whether we choose them or reach for them out of habit, simply to avoid a few seconds of discomfort. "
        "The second pattern, repeated throughout the day, quietly removes the empty spaces in which reflection "
        "used to happen.\n"
        "\n"
        "Some people respond by building small pockets of boredom back into their day: a walk without "
        "earphones, a commute spent looking out of the window, ten minutes before sleep with no screen. These "
        "are not dramatic changes, and nobody should expect a brilliant idea on the first try. The point is to "
        "give the mind room to do the slow, unplanned work that it cannot do while it is being entertained. "
        "Boredom, in this view, is not wasted time. It is time the mind uses for itself."),
        (Q("What is the writer's main argument?",
           ("Phones should be banned in public places.",
            "Escaping every moment of boredom may cost us the wandering, reflective thinking that new ideas come "
            "from.",
            "Focused work is less useful than daydreaming.",
            "Boredom is a kind of rest."), 1,
           "quietly removes the empty spaces in which reflection used to happen", "main_idea",
           "Habitual scrolling can displace the unplanned reflection that helps ideas form. The writer still "
           "values focused work and deliberate phone use."),
         Q("How does the passage describe boredom?",
           ("A state of deep rest", "A restless state in which the mind is awake but has nothing in front of it",
            "A sign of tiredness", "A habit formed by phones"), 1,
           "It is a restless state: the mind is awake, looking for something to do, and finding nothing in front of it.", "detail",
           "It is stated at the start of the second paragraph."),
         Q("Why might a walk after studying two unrelated problems suggest a new solution?",
           ("Because focused work is tiring.",
            "Because attention can move between the problems and reveal a connection.",
            "Because walking guarantees a period of complete rest.",
            "Because short content is harmful."), 1,
           "new ideas often come from connecting things that do not obviously belong together", "inference",
           "If ideas arise from unexpected connections, a break from narrow focus may let insights from one "
           "problem help with another."),
         Q("Which of these would the writer see as the kind of phone use that crowds out reflection?",
           ("Choosing to read a long article on the train.",
            "Calling a friend for a real conversation.",
            "Opening an app out of habit to avoid a few seconds of waiting.",
            "Listening to an album you picked in advance."), 2,
           "reach for them out of habit, simply to avoid a few seconds of discomfort", "application",
           "The difference the writer draws is choice against habit; the other three are things chosen."),
         Q("What is the tone of the last paragraph?",
           ("Alarmed and urgent", "Practical, and modest about what to expect", "Mocking towards phone users",
            "Doubtful that boredom helps at all"), 1,
           "These are not dramatic changes, and nobody should expect a brilliant idea on the first try.", "attitude",
           "It suggests small steps and warns against expecting quick results: practical and modest, not alarmed."))),
    Passage("rc_floods", "Why cities flood", (
        "Every monsoon, news channels show the same pictures: cars stalled in knee-deep water, commuters wading "
        "through underpasses, a city brought to a halt by a few hours of heavy rain. The usual explanation is "
        "that the rain was unusually heavy. Sometimes it was. But cities that flood year after year are rarely "
        "just unlucky with the weather. More often, the rain is meeting a city that has slowly lost its ability "
        "to absorb and carry water.\n"
        "\n"
        "Consider what happens to rain on open ground. Much of it soaks into the soil, some is held by plants, "
        "and the rest runs off slowly into streams, ponds and low-lying land. Now cover that ground with roads, "
        "roofs and paving. Almost none of the water can soak in, so nearly all of it runs off, and it runs off "
        "quickly. A street that once handled a heavy shower without trouble now has to carry far more water in "
        "far less time.\n"
        "\n"
        "The timing matters as much as the amount. On open ground, the water from a storm may take hours to "
        "reach the streams, so the flow rises and falls gently. In a paved area, water can arrive within "
        "minutes and the peak can be far higher. A drain sized for the old, slow peak may cope for years and "
        "then fail suddenly once enough new roofs and roads have been added upstream, which is why flooding can "
        "seem to appear out of nowhere in a place that was safe a decade earlier.\n"
        "\n"
        "Cities once had places to put that water. Lakes, tanks and marshy areas collected the overflow and "
        "released it gradually. As land became valuable, many of these were filled in and built over, often "
        "legally and with good intentions, to provide housing or roads. Each project made sense on its own. "
        "Together, they removed the city's natural storage, and the water that used to rest in a lake now "
        "enters someone's ground-floor flat.\n"
        "\n"
        "Drains are the obvious answer, and in many cities they are too small, too old or blocked with plastic "
        "and silt. Cleaning them before the monsoon helps. But drains alone cannot solve the problem, because a "
        "drain only moves water somewhere else, and that somewhere is often a river or a low-lying "
        "neighbourhood that floods instead. Building ever larger drains can simply pass the trouble downstream.\n"
        "\n"
        "The approaches that work best tend to slow the water down rather than only speeding it away. Restoring "
        "old lakes, protecting the remaining wetlands, building parks that can safely hold water for a few "
        "hours, and allowing rainwater to soak into the ground through porous paving all reduce the peak flow "
        "that overwhelms a city. None of them is as dramatic as a new tunnel, and a citywide programme may take "
        "several seasons. That may be one reason they are chosen less often than they deserve to be."),
        (Q("According to the passage, the main reason some cities flood every year is that:",
           ("the monsoon has become much heavier everywhere.",
            "the city has lost much of its ability to absorb and store rainwater.",
            "people throw plastic into the drains.",
            "news channels exaggerate the problem."), 1,
           "the rain is meeting a city that has slowly lost its ability to absorb and carry water", "main_idea",
           "The passage grants that rain is sometimes heavy, then says that is rarely the reason for floods every "
           "year; blocked drains are one part of a larger story."),
         Q("What happens to rain that falls on roads and roofs?",
           ("Most of it soaks into the soil.", "Nearly all of it runs off, and quickly.",
            "Plants hold most of it.", "It evaporates before it reaches the drains."), 1,
           "nearly all of it runs off, and it runs off quickly", "detail",
           "It is stated in the second paragraph."),
         Q("Why does the writer say that each project to fill in a lake 'made sense on its own'?",
           ("To show that the people behind them were dishonest.",
            "To point out that the harm came from many reasonable decisions added together, not from one bad one.",
            "To argue that the lakes were of no use.",
            "To praise the housing that was built."), 1,
           "Each project made sense on its own. Together, they removed the city's natural storage", "purpose",
           "The contrast between 'each' and 'together' shows how decisions that look sensible separately can "
           "collectively remove vital storage."),
         Q("If one district speeds up drainage while the receiving neighbourhood stays unchanged, what risk follows?",
           ("Drains are too expensive to build.",
            "A drain moves water somewhere else, which may then flood instead.",
            "Larger drains block more easily.",
            "Drains stop working during the monsoon."), 1,
           "a drain only moves water somewhere else, and that somewhere is often a river or a low-lying "
           "neighbourhood that floods instead", "inference",
           "Moving water out faster may increase the volume reaching a low-lying district at once. The risk can "
           "shift downstream."),
         Q("What does the last sentence suggest about why the slower solutions are chosen less often?",
           ("They do not work.",
            "They can be less visible and take several seasons to implement.",
            "They are not allowed in most cities.",
            "People dislike parks."), 1,
           "None of them is as dramatic as a new tunnel, and a citywide programme may take several seasons.", "inference",
           "Less dramatic changes that take several seasons may attract less support than a visible project."))),
    Passage("rc_kitchen", "The open kitchen", (
        "In many new restaurants the kitchen is no longer hidden behind a swinging door. Diners can watch the "
        "cooks chop, stir and plate their food through a glass wall or across a counter. It is easy to see this "
        "as a fashion, a way to make dinner feel like a show. But consider a quieter possibility: when the "
        "cooks and the diners can see each other, both of them behave a little differently.\n"
        "\n"
        "For the diners, seeing the work changes how they judge the result. A plate that arrives after ten "
        "minutes feels slow when its preparation is invisible. When you have watched a cook make the sauce, "
        "rest the meat and wipe the edge of the plate, the same ten minutes feel like care. People tend to "
        "value effort they can see, and to discount effort they cannot. The food has not changed; the diner's "
        "understanding of it has.\n"
        "\n"
        "For the cooks, the change can be larger than expected. In a closed kitchen, the people who eat the "
        "food are an idea, a ticket on a rail. In an open one, they are faces. Cooks in such kitchens may take "
        "more pride in small details, partly because someone might be watching, but also because they can see a "
        "customer's reaction to the dish they made. A smile at the next table is a kind of feedback that no "
        "ticket provides.\n"
        "\n"
        "Something similar happens to mistakes. In a hidden kitchen, a burnt batch can be thrown away and "
        "remade without anyone outside knowing. In an open one, the diners may see it happen. The prospect of "
        "being seen may make kitchens more careful rather than more anxious, because the team plans its work so "
        "that fewer things go wrong in the first place. Diners, for their part, are often more forgiving than "
        "expected; seeing a cook calmly remake a dish can raise their trust instead of lowering it.\n"
        "\n"
        "There are costs. An open kitchen must be kept clean and calm at all times, since every dropped pan and "
        "raised voice is now part of the evening. Some cooks find the constant visibility tiring, and a kitchen "
        "designed to be seen may be less efficient than one designed only to cook in. Not every restaurant "
        "benefits; a busy takeaway counter has little to gain from an audience.\n"
        "\n"
        "The idea is not limited to restaurants. Offices, hospitals and software teams have all experimented "
        "with making their work more visible to the people it serves, through tours, shared dashboards or "
        "simply letting users talk to the people who build things. The results are mixed, but the underlying "
        "point holds: people tend to trust work they can see, and workers tend to care more about people they "
        "can see. Making that connection visible is sometimes worth the discomfort it brings."),
        (Q("What is the passage mainly about?",
           ("How to design a restaurant kitchen efficiently.",
            "How making work visible changes the behaviour of both the people doing it and the people it serves.",
            "Why diners prefer fast service.",
            "Why open kitchens should replace closed ones everywhere."), 1,
           "when the cooks and the diners can see each other, both of them behave a little differently", "main_idea",
           "The diner sees the effort and the cook sees the reaction. The author extends this two-way effect "
           "beyond restaurants while acknowledging costs."),
         Q("Two diners receive identical dishes after the same wait. Only one saw the preparation. Why might that "
           "diner judge the service more favourably?",
           ("The food is actually cooked faster.",
            "Having watched the work, the diner sees the time as care rather than delay.",
            "Diners are given something free while they wait.",
            "The cooks explain every step aloud."), 1,
           "the same ten minutes feel like care", "inference",
           "The visible work changes how the diner interprets the elapsed time even if the dish and the wait are "
           "identical."),
         Q("In a closed kitchen, the diners are 'a ticket on a rail'. What does this suggest?",
           ("Diners pay before they eat.",
            "To the cooks, diners are an order to be filled rather than people they can see.",
            "Cooks identify diners by where they sit in the restaurant.",
            "The kitchen runs on a computer system."), 1,
           "the people who eat the food are an idea, a ticket on a rail", "vocabulary",
           "The next sentence gives the contrast: 'In an open one, they are faces'."),
         Q("Which of these does the passage give as a cost of an open kitchen?",
           ("The food becomes more expensive.",
            "A dropped pan or raised voice can disturb diners.",
            "Diners eat more slowly.",
            "Cooks receive less feedback."), 1,
           "every dropped pan and raised voice is now part of the evening", "detail",
           "Cooks get more feedback, not less (the smile at the next table); the other two are not in the passage."),
         Q("Which statement would the writer most likely agree with?",
           ("Every workplace should be made fully visible to the people it serves.",
            "Letting people see the work can build trust and care, though it has costs and does not suit every case.",
            "Visibility matters only in restaurants.",
            "Workers care less when they are watched."), 1,
           "people tend to trust work they can see, and workers tend to care more about people they can see. "
           "Making that connection visible is sometimes worth the discomfort it brings.", "attitude",
           "'Mixed' results, 'sometimes worth the discomfort' and the takeaway counter all rule out 'every'; the last "
           "paragraph takes the idea beyond restaurants."))),
)

#: Grammar at the level of a placement or CAT verbal section. Four kinds:
#:   "error"       spot the part with the error; the options are the sentence's parts, then "No error"
#:   "correction"  the best version of the [bracketed] part; the first option keeps it as written
#:   "pick"        what fits the blank (___)
#:   "which"       which sentence is correct
#: Each item tests a rule that written English agrees on. Nothing here marks an established Indian English usage
#: wrong, and items where usage is divided (collective nouns, "since three months", "explain me", indirect questions
#: like "where is the meeting", "As ..., so ...") are left out on purpose.
NO_ERROR = "No error"

GRAMMAR: tuple[GrammarItem, ...] = (
    # ---- spot the error
    GrammarItem("ge_neither_nor", "error", "Neither the trainees nor the interns was told about the change in the deadline until Friday morning.",
                ("Neither the trainees nor the interns", "was told about", "the change in the deadline",
                 "until Friday morning.", NO_ERROR), 1,
                "Both subjects are plural. The verb must be plural too, so write 'were told'."),
    GrammarItem("ge_one_of", "error", "One of the main reasons for the delays were that the team did not have access to the test servers.",
                ("One of the main reasons for the delays", "were that the team", "did not have access",
                 "to the test servers.", NO_ERROR), 1,
                "The subject is 'one', not 'reasons': one of the reasons was."),
    GrammarItem("ge_not_only", "error", "The new policy affects not only the students but also the faculty and staff.",
                ("The new policy affects", "not only the students", "but also", "the faculty and staff.", NO_ERROR),
                4, "Correct as it stands: 'affects' is the verb, and 'not only the students' matches 'but also the "
                   "faculty and staff'."),
    GrammarItem("ge_number_of", "error", "The number of students who opted for electives have increased sharply this year.",
                ("The number of students", "who opted for electives", "have increased", "sharply this year.",
                 NO_ERROR), 2,
                "'The number of ...' is one number, so it takes a singular verb: the number has increased. ('A "
                "number of students have' is different: it means many students.)"),
    GrammarItem("ge_despite_of", "error", "He insisted on paying the bill, despite of my protests.",
                ("He insisted on", "paying the bill,", "despite of", "my protests.", NO_ERROR), 2,
                "'Despite' takes no 'of'. Use 'despite my protests' or 'in spite of my protests'."),
    GrammarItem("ge_between_you", "error", "Between you and I, the second proposal is far stronger than the first.",
                ("Between you and I,", "the second proposal", "is far stronger", "than the first.", NO_ERROR), 0,
                "After a preposition such as 'between', use the object form: between you and me."),
    GrammarItem("ge_no_sooner", "error", "On Monday, no sooner did the results come out when the website crashed under the surge in traffic.",
                ("On Monday,", "no sooner did the results come out when", "the website crashed", "under the surge in traffic.", NO_ERROR),
                1, "The pairs are fixed: 'no sooner ... than' and 'hardly ... when'. Here: no sooner did the results "
                   "come out than the website crashed."),
    GrammarItem("ge_along_with", "error", "The professor, along with her students, are attending the conference next week.",
                ("The professor, along with her students,", "are attending", "the conference", "next week.",
                 NO_ERROR), 1,
                "'Along with', 'as well as' and 'together with' do not make the subject plural: the professor is "
                "attending."),
    GrammarItem("ge_every_and", "error", "Every student and teacher in the department have signed the petition.",
                ("Every student and teacher", "in the department", "have signed", "the petition.", NO_ERROR), 2,
                "'Every A and B' is taken one at a time, so the verb is singular: every student and teacher has "
                "signed."),
    GrammarItem("ge_comprises", "error", "The selection panel comprises of five members from three departments.",
                ("The selection panel", "comprises of", "five members", "from three departments.", NO_ERROR), 1,
                "Here the whole is the subject and the members are the parts. Write 'the panel comprises five members' "
                "or 'the panel consists of five members'."),
    # ---- correct the bracketed part
    GrammarItem("gc_not_only", "correction", "[Not only she designed the app but also] marketed it herself.",
                ("Not only she designed the app but also", "Not only did she designed the app but also",
                 "She not only designed the app but also", "She designed not only the app but also"), 2,
                "Keeping 'she' first lets 'not only' and 'but also' introduce matching verbs, 'designed' and "
                "'marketed'. Fronting 'not only' would require 'did she design'."),
    GrammarItem("gc_parallel_list", "correction", "The internship taught me [how to write clean code, to test it and documenting] my work.",
                ("how to write clean code, to test it and documenting", "how to write clean code, test it and document",
                 "writing clean code, to test it and document", "how to write clean code, testing it and to document"),
                1, "Items in a list take the same form: how to write, test and document."),
    GrammarItem("gc_dangling", "correction", "[Walking into the lab, the smell of burnt wire] made everyone cough.",
                ("Walking into the lab, the smell of burnt wire", "As we walked into the lab, the smell of burnt wire",
                 "Walking into the lab, burnt wire's smell", "Having walked into the lab, the smell of burnt wire"), 1,
                "In this sentence the person walking must be named. The smell cannot walk, so 'As we walked into the "
                "lab' supplies the missing subject."),
    GrammarItem("gc_prefer_to", "correction", "She prefers [working alone than working] in a group.",
                ("working alone than working", "working alone to working", "to work alone than working",
                 "work alone rather to work"), 1,
                "'Prefer A to B': she prefers working alone to working in a group. ('Would rather A than B' is the "
                "other pattern.)"),
    GrammarItem("gc_fewer", "correction", "[Fewer of the applicant] met the revised entry requirements this year.",
                ("Fewer of the applicant", "Fewer applicants", "Fewer applicant", "Fewer of applicants"), 1,
                "'Applicants' is a plural count noun. 'Fewer applicants' compares the number with a previous year. "
                "After 'of the' the count noun must also be plural."),
    GrammarItem("gc_effect", "correction", "The new rules had a major [affect on] how the teams were marked.",
                ("affect on", "effect on", "effect over", "affect over"), 1,
                "Here 'a major' calls for a noun meaning a result. The usual phrase is 'an effect on'. The verb "
                "'affect' would fit 'The rules affected the marks'."),
    GrammarItem("gc_if_had", "correction", "He did no revision and failed. [If he studies harder last semester,] he would have cleared the exam.",
                ("If he studies harder last semester,", "If he had studied harder last semester,",
                 "If he had study harder last semester,", "If he has studied harder last semester,"), 1,
                "For a past that did not happen: if + had + past participle, then would have + past participle."),
    GrammarItem("gc_than_by", "correction", "The survey found that the app was used [more often by students then by teachers].",
                ("more often by students then by teachers", "more often by students than by teachers",
                 "more often by students as by teachers", "more often by students to by teachers"), 1,
                "'More often' introduces a comparison, so use 'than'. 'Then' indicates time or sequence. Repeating 'by' "
                "makes the two groups easy to compare."),
    GrammarItem("gc_who_believed", "correction", "The director, [whom the board believed would resign,] stayed on for another year.",
                ("whom the board believed would resign,", "who the board believed would resign,",
                 "whom the board believed would resigned,", "who the board believed that would resign,"), 1,
                "The relative pronoun is the subject of 'would resign'. Read the embedded clause as 'he would resign', "
                "so the corresponding form is 'who'."),
    GrammarItem("gc_each_has", "correction", "[Each of the three proposals have] its own risks.",
                ("Each of the three proposals have", "Each of the three proposals has",
                 "All of the three proposals has", "Each one of the three proposals have"), 1,
                "'Each' is the subject and is singular: each of the proposals has. 'Its own' agrees with it."),
    GrammarItem("gc_wordy", "correction", "[Due to the fact the server being down,] the demo was postponed.",
                ("Due to the fact the server being down,", "Because the server was down,",
                 "Because of the server was down,", "Owing to the server was down,"), 1,
                "'Because' introduces the full clause 'the server was down'. With 'because of' or 'owing to', use a "
                "noun phrase such as 'the outage'."),
    GrammarItem("gc_senior_to", "correction", "She is [senior to me by two years and junior than] my brother.",
                ("senior to me by two years and junior than", "senior to me by two years and junior to",
                 "senior than me by two years and junior to", "senior from me by two years and junior to"), 1,
                "To compare two people in this construction, use 'senior to' and 'junior to'. The age difference is "
                "given separately by 'by two years'."),
    GrammarItem("gc_neither_of", "correction", "[Neither of the two solution is] efficient enough for this input.",
                ("Neither of the two solution is", "Neither of the two solutions is",
                 "Neither of the two solution has", "Neither of the two solutions be"), 1,
                "After 'of the two' the count noun must be plural. 'Neither of the two solutions is' uses a standard "
                "singular verb. The error being tested is the noun form."),
    GrammarItem("gc_that_whether", "correction", "The manager needed to know [whether the work could be finish] by Friday.",
                ("whether the work could be finish", "whether the work could be finished", "whether the work could finished",
                 "whether the work could been finished"), 1,
                "The work receives the action, so use the passive 'could be finished'. 'Whether' introduces the uncertainty."),
    # ---- fill the blank
    GrammarItem("gp_even_though", "pick", "The proposal was rejected, ___ the team had worked on it for weeks.",
                ("despite", "even though", "in spite", "however"), 1,
                "A full clause (subject + verb) follows 'even though' or 'although'; 'despite' needs a noun: despite "
                "weeks of work."),
    GrammarItem("gp_future_perfect", "pick", "By the time the auditors arrive tomorrow, we ___ reviewing the files for exactly a week.",
                ("will have", "will have been", "have been", "will being"), 1,
                "The week of work leads up to a future point. The future perfect continuous uses 'will have been' "
                "followed by 'reviewing'."),
    GrammarItem("gp_high_time", "pick", "It is high time the company ___ its hiring process.",
                ("updates", "updated", "will update", "has updated"), 1,
                "'It is high time' takes the past form, though it means now: it is high time we left."),
    GrammarItem("gp_hardly_when", "pick", "Hardly had we reached the venue ___ it started to pour.",
                ("than", "when", "then", "that"), 1, "'Hardly ... when' and 'no sooner ... than' are fixed pairs."),
    GrammarItem("gp_which_comma", "pick", "The software, ___ was released last year, is already outdated.",
                ("that", "which", "what", "who"), 1,
                "A clause set off by commas, adding information rather than picking one out, takes 'which', not "
                "'that'."),
    GrammarItem("gp_deny_ing", "pick", "He denied ___ the files without permission.",
                ("to have accessed", "having accessed", "to access", "that he accessing"), 1,
                "'Deny' is followed by an -ing form (or a 'that' clause): he denied having accessed the files."),
    GrammarItem("gp_would_rather", "pick", "I would rather you ___ the presentation tomorrow.",
                ("to give", "gave", "will give", "giving"), 1,
                "With a different subject, 'would rather you gave' expresses a preference about tomorrow. The past form "
                "here refers to a future action."),
    GrammarItem("gp_not_until", "pick", "Not until the results were announced ___ how close the vote had been.",
                ("we realised", "did we realise", "we did realise", "did we realised"), 1,
                "After the opening 'Not until' clause, put the auxiliary before the subject. Use the base form after "
                "'did', giving 'did we realise'."),
    GrammarItem("gp_had_been", "pick", "Had the bug been reported earlier, yesterday's release ___ delayed by two hours.",
                ("would not have", "would not have been", "will not be", "had not been"), 1,
                "Both the condition and its result refer to the past. The release received the action, so the passive "
                "result is 'would not have been delayed'."),
    GrammarItem("gp_conjunction", "pick", "The report should be read ___ the appendix, which explains the method.",
                ("along", "in conjunction with", "in conjunction to", "together to"), 1,
                "The fixed phrase is 'in conjunction with'."),
    # ---- which sentence is correct
    GrammarItem("gw_list_was", "which", "Which sentence is correct?",
                ("The list of requirements were finalised yesterday.", "The list of requirements was finalised yesterday.",
                 "The list of requirement were finalised yesterday.", "The lists of requirements was finalised yesterday."),
                1, "The subject is 'the list' (one list); 'of requirements' only describes it."),
    GrammarItem("gw_its", "which", "Which sentence is correct?",
                ("The team has submitted it's final report.", "The team has submitted its final report.",
                 "The team has submitted it's' final report.", "The team has submitted their's final report."), 1,
                "'Its' marks possession. 'It's' means 'it is' or 'it has'. Neither contraction fits before 'final "
                "report', and 'theirs' takes no apostrophe."),
    GrammarItem("gw_look_forward", "which", "Which sentence is correct?",
                ("I look forward to meeting you on Monday.", "I look forward to meet you on Monday.",
                 "I am looking forward to meet you on Monday.", "I look forward for meeting you on Monday."), 0,
                "In 'look forward to', 'to' is a preposition, so the verb takes -ing: look forward to meeting."),
    GrammarItem("gw_attached", "which", "Which sentence is correct?",
                ("Please find attached the documents you asked for.", "Please find the attached documents what you asked for.",
                 "Please find attached the documents which you asked.", "Please find attached of the documents you asked for."),
                0, "The documents are what the reader requested. Here 'asked for' means 'requested', so write 'the "
                   "documents you asked for'. A relative 'what' cannot follow 'the documents' here."),
    GrammarItem("gw_like_with_like", "which", "Which sentence is correct?",
                ("Her salary is higher than her manager.", "Her salary is higher than her manager's.",
                 "Her salary is more high than her manager's.", "Her salary is higher then her manager's."), 1,
                "Compare like with like: her salary with her manager's salary, not with her manager."),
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

GRAMMAR_PER_ROUND = 10
SPEAKING_LIMIT_S = 90
CONVERSATION_REPLIES = 6        # the partner closes after this many replies from the student

BY_ID: dict[str, object] = {x.id: x for x in (*LISTENING, *READING, *GRAMMAR, *SPEAKING, *TOPICS,
                                                *RETIRED_READING, *RETIRED_GRAMMAR)}
