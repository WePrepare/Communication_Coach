"""Reading drafts, batch E (2026-12-21). Not live until approved."""
from __future__ import annotations

from ..round_bank import Passage as P
from ..round_bank import Question as Q


def _t(*paragraphs: str) -> str:
    return "\n\n".join(paragraphs)


ITEMS: tuple[P, ...] = (
    P("rd_putting_off", "Why we put things off", _t(
        "Almost every student knows the pattern. An assignment is given with three weeks to spare. For two and a half weeks it sits untouched, while the student does other things, some of them useful and some not. Then, in the last few days, it is finished in a rush, often well enough to pass but rarely as well as it could have been. The question is why people who know this pattern repeat it.",
        "The usual explanation is laziness, but it fits the facts poorly. People who put things off are often busy; they simply do other things. A better explanation is that the mind treats present costs and future rewards unequally. The discomfort of starting a hard task is felt now, while the benefit of having started early arrives weeks later. Faced with that trade, the present tends to win, even when we would choose differently if both were equally close.",
        "Emotion plays a larger part than most people admit. A task that is unclear, boring or likely to expose a weakness produces a small feeling of unease. Putting it off removes the feeling at once, which is why avoidance can be so tempting. In this sense, delay is less a failure to manage time than a way of managing mood, and it works in the short term, which is exactly what makes it hard to break.",
        "Deadlines that are far away make things worse, because they make the task feel optional for now. This is why large projects are so often left late. A single due date at the end of a semester provides almost no pressure until it is close, while several smaller deadlines spread across the term pull the work forward. Many students do better when they set their own early deadlines and tell someone else about them.",
        "Another useful approach is to shrink the first step until it is almost too small to refuse. 'Write the essay' is hard to begin; 'open the document and write the title' is easy. Once started, people often continue, because the unease that kept them away was mostly about starting. The goal is not to finish in one sitting but to turn an unclear task into a clear, small action.",
        "It also helps to make the task less uncomfortable rather than to rely on willpower. Working in the "
        "same place at the same time each day, removing the phone from the desk, or working beside a friend who "
        "is also studying all reduce the number of decisions that have to be made. Each decision is a chance to "
        "choose something easier, so fewer decisions mean fewer chances to drift.",
        "None of this cures the habit entirely, and occasional delay can be harmless or even useful, since some "
        "ideas improve with time. The aim is not to become a different person but to notice the pattern early, "
        "understand that it is driven by feelings about the task rather than by a lack of character, and "
        "arrange things so that starting is the easy choice rather than the hard one.",
    ), (
        Q("What is the main idea of the passage?",
          ("Students who put things off are lazy.",
           "Putting things off comes largely from how we weigh present discomfort against later rewards, and changing how tasks are set up can ease it.",
           "Assignments should have shorter deadlines.",
           "Delay always leads to failure."), 1,
          "the mind treats present costs and future rewards unequally", "main_idea",
          "The passage rejects laziness in the second paragraph, and it says rushed work is 'often well enough to pass', so 'always leads to failure' is wrong."),
        Q("According to the passage, why do several small deadlines help?",
          ("They make the work easier.", "They pull the work forward instead of leaving it to the end.",
           "Teachers mark them more kindly.", "They replace the final exam."), 1,
          "several smaller deadlines spread across the term pull the work forward", "detail",
          "It is stated in the fourth paragraph."),
        Q("Why might a student who keeps a careful timetable still postpone a difficult assignment?",
          ("People delay only when they are sad.",
           "Putting a task off removes the unease it causes straight away, even though the task remains.",
           "People who delay are good at controlling their feelings.",
           "Mood decides how fast people work."), 1,
          "Putting it off removes the feeling at once", "inference",
          "The timetable organises time but does not remove anxiety about the task. Postponing it brings "
          "immediate relief."),
        Q("In the fifth paragraph, what does it mean to 'shrink the first step until it is almost too small to refuse'?",
          ("To make the whole task smaller.",
           "To make the first action so small and clear that starting takes almost no effort.",
           "To lower the standard of the final work.",
           "To hand the task to someone else."), 1,
          "'open the document and write the title' is easy", "vocabulary",
          "The paragraph's own example shows the idea: the task stays the same, only the first action becomes tiny."),
        Q("What is the writer's attitude to occasional delay?",
          ("It should be avoided at all costs.", "It can be harmless or even useful, since some ideas improve with time.",
           "It is a sign of weak character.", "It is the main reason for poor results."), 1,
          "occasional delay can be harmless or even useful, since some ideas improve with time", "attitude",
          "The last paragraph says this, and adds that the habit is driven by feelings, not by a lack of character."),
    )),
    P("rd_rooftop", "The arithmetic of a rooftop", _t(
        "A family thinking about solar panels for their roof faces a decision that looks simple and is not. The "
        "panels cost a large sum at the start, and in return they may reduce the electricity bill for many "
        "years. Whether that trade makes sense depends on a handful of numbers, and on how honestly the family "
        "is willing to think about time.",
        "The first number is the cost, including the panels, the inverter that converts their output for household use, the wiring and the installation. Subsidies, where available, reduce it. The second is how much electricity the panels will produce, which depends on the direction the roof faces, the shade from nearby buildings and trees, and how much sun the region gets across the year. The third is the price of the electricity they replace.",
        "For a family using the electricity it generates, these numbers give a simple estimate of the payback "
        "period: the number of years before the money saved equals the money spent. Suppose the panels last "
        "twenty-five years. Recovering the initial cost in five or six years might then look attractive. A "
        "payback of fifteen years, because the roof is shaded or the household uses little electricity, may not "
        "be worth the trouble. Two neighbours on the same street can reach opposite conclusions, and both can "
        "be right.",
        "This simple calculation holds annual savings constant and leaves out some costs. It ignores the fact "
        "that money spent today could have earned interest elsewhere, which makes a long payback look better "
        "than it is. It assumes electricity prices will stay the same, when they may rise and make the panels "
        "more valuable. And it says nothing about upkeep: panels need cleaning, especially in dusty places, and "
        "inverters may need replacing during the panels' life.",
        "There are also questions that are not about money. Some families value a system designed with battery "
        "backup because it can keep essential appliances running during power cuts. Others care about the "
        "pollution avoided by burning less coal. These are real benefits, but they should be counted honestly "
        "rather than used to cover a decision that does not make financial sense.",
        "The same habit of thought applies to many decisions that trade an upfront cost for a stream of later benefits: buying an expensive but efficient appliance, paying for a course, or spending a weekend automating a tedious task. In each case it helps to estimate the payback, to ask what the estimate leaves out, and to be clear about which benefits are measurable and which are matters of preference.",
        "What makes such decisions hard is not the arithmetic, which is simple once the numbers are known. It is that the cost is certain and immediate while the benefits are uncertain and spread over years. People who make these decisions well are not necessarily better at mathematics. They are better at taking the future seriously without pretending to know it exactly.",
    ), (
        Q("What is the passage mainly about?",
          ("Why every family should install solar panels.",
           "How to think through a decision that trades a large upfront cost for savings spread over many years.",
           "How solar panels are manufactured.",
           "Why electricity prices always rise."), 1,
          "Whether that trade makes sense depends on a handful of numbers, and on how honestly the family is willing to think about time.",
          "main_idea",
          "The passage says neighbours can reach opposite conclusions, so 'every family' is wrong, and the sixth paragraph applies the same thinking to other decisions."),
        Q("According to the passage, which of these affects how much electricity the panels produce?",
          ("The colour of the house.", "Shade from nearby buildings and trees.",
           "The number of people in the family.", "The price of the inverter."), 1,
          "the shade from nearby buildings and trees", "detail", "It is one of the factors listed in the second paragraph."),
        Q("Why can two neighbours on the same street reach opposite conclusions and both be right?",
          ("One of them must have made a mistake in the arithmetic.",
           "Their shade or their electricity use can differ, giving them very different payback periods.",
           "Subsidies are given to only one house per street.",
           "Solar panels work only on some streets."), 1,
          "because the roof is shaded or the household uses little electricity", "inference",
          "The third paragraph ties a long payback to shade or low use, both of which can differ between neighbouring houses."),
        Q("Which of these does the passage say the payback period ignores?",
          ("The cost of the panels.", "That money spent today could have earned interest elsewhere.",
           "Today's price of electricity.", "How much sun the region gets."), 1,
          "It ignores the fact that money spent today could have earned interest elsewhere", "detail",
          "The other three are inputs to the payback period, listed in the second paragraph."),
        Q("How does the writer view non-financial reasons for installing panels, such as reducing pollution?",
          ("As irrelevant.",
           "As real benefits that should be counted honestly, not used to cover a poor financial decision.",
           "As more important than any cost.", "As excuses invented by sellers."), 1,
          "These are real benefits, but they should be counted honestly rather than used to cover a decision that "
          "does not make financial sense.", "attitude",
          "The fifth paragraph accepts these benefits and warns against using them to hide a decision that does not add up."),
    )),
    P("rd_home_ground", "Why teams win more at home", _t(
        "In almost every team sport that has been studied, teams win more often at home than away. The pattern holds in cricket, football and basketball, across countries and decades, though its size varies. Fans tend to explain it simply: the crowd lifts the home team. The real explanation is more interesting, and it says something about how all of us perform under pressure.",
        "Travel is the most obvious factor. An away team may have spent hours on a bus or a plane, slept in an unfamiliar bed and eaten unfamiliar food. Yet when researchers compare teams that travel short distances with those that travel far, travel alone explains only part of the advantage. Teams playing a neighbour from the same city still tend to do better at home. Something else must be at work.",
        "Familiarity matters more in some sports than others. A cricket team knows how its home pitch behaves on the third day, how the ball swings in the evening breeze, and how the light changes late in the afternoon. Visiting players have to learn these things during the match. In sports where the playing surface is standard, this advantage shrinks, and it is often largest where conditions vary most.",
        "The crowd does play a part, but perhaps not the part fans imagine. One of the clearest effects of a loud home crowd appears to be on the officials. Close decisions, which could reasonably go either way, tend to favour the home side slightly more often than chance would suggest. Officials are not dishonest; they are human, and thousands of people reacting to every decision is a kind of pressure few people can ignore completely.",
        "Some evidence for this came from matches played without spectators, when stadiums were closed for health reasons. In several sports the home advantage shrank noticeably in those empty grounds, though it did not disappear. The remaining advantage was presumably due to travel and familiarity, which had not changed.",
        "Players themselves respond to the setting too. Some perform better in front of a supportive crowd, while others find the expectation heavy. A home crowd that turns impatient can make its own team tense. The effect of an audience, in other words, depends on how the person being watched interprets it: as support or as judgement.",
        "This last point applies far beyond sport. Interviews, presentations and exams all put us in front of an audience, and much of the difference between people who perform well and those who freeze lies in how they read that audience. Familiarity helps too. Visiting the venue beforehand, practising in similar conditions, and treating the interviewer as a colleague rather than a judge all give a candidate something like a home advantage.",
    ), (
        Q("What does the passage mainly explain?",
          ("Why fans are louder at home matches.",
           "The several reasons teams do better at home, and what they suggest about performing under pressure.",
           "Why officials are dishonest.",
           "Why cricket is harder than football."), 1,
          "The real explanation is more interesting, and it says something about how all of us perform under pressure.",
          "main_idea",
          "Travel, familiarity, officials and players' own responses are all covered, and the fourth paragraph says officials are not dishonest."),
        Q("According to the passage, what happened to home advantage in matches played without spectators?",
          ("It disappeared completely.", "It shrank noticeably but did not disappear.", "It grew larger.",
           "It passed to the away team."), 1,
          "In several sports the home advantage shrank noticeably in those empty grounds, though it did not disappear.",
          "detail", "It is stated in the fifth paragraph."),
        Q("Why does the writer think the advantage that remained in empty stadiums came from travel and familiarity?",
          ("Officials were absent from those matches.",
           "Those two factors had not changed when the crowds were removed.",
           "Players travelled further during that period.",
           "Home pitches were changed."), 1,
          "The remaining advantage was presumably due to travel and familiarity, which had not changed.", "inference",
          "With the crowd gone, the factors still present were the ones that had not changed; officials were still there, only the spectators were not."),
        Q("Why does the writer mention teams playing a neighbour from the same city?",
          ("To show that travel cannot be the whole explanation, since such teams still do better at home.",
           "To show that city rivalries are intense.",
           "To argue that teams should not travel.",
           "To show that crowds matter most in local matches."), 0,
          "Teams playing a neighbour from the same city still tend to do better at home.", "purpose",
          "A neighbour travels very little, so if home advantage remains, travel alone cannot explain it, as the paragraph says."),
        Q("According to the last paragraph, how could a candidate get 'something like a home advantage' at an interview?",
          ("Bring friends to wait outside the room.",
           "Visit the venue beforehand, practise in similar conditions, and treat the interviewer as a colleague.",
           "Ask for the interview to be held at their own college.",
           "Avoid preparing, so as to stay relaxed."), 1,
          "Visiting the venue beforehand, practising in similar conditions, and treating the interviewer as a colleague rather than a judge",
          "application", "These are the paragraph's own suggestions: familiarity, and reading the audience as support rather than judgement."),
    )),
    P("rd_language_change", "Why languages never stand still", _t(
        "Every generation seems to believe that its language is getting worse. Older speakers complain about new slang, shortened words and borrowed phrases, and young speakers find their grandparents' expressions stiff or odd. Both are describing the same thing from different ends: a language that is changing, as every living language always has. The real puzzle is not why languages change, but why the change so often feels like decay.",
        "Change comes from many sources. New things need new names, so words like 'selfie' and 'download' appear. Contact between languages brings borrowings: English took thousands of words from French and Latin, and Indian languages and English have borrowed from each other for centuries. Words also drift in meaning. 'Nice' once meant foolish, and 'awful' once meant full of awe.",
        "Some change comes from the simple effort of speaking quickly. Long phrases shrink, sounds blur "
        "together, and a shorter form can become the normal one. 'Going to' becomes 'gonna' in casual speech. "
        "Many of the forms that are standard today began as exactly this kind of shortcut, and were once "
        "criticised by people who preferred the older, fuller version.",
        "Why, then, does change feel like decay? Part of the answer is that we learn the language at a particular moment and treat that moment's version as correct. The forms we grew up with feel natural, while newer ones feel like mistakes. Another part is that language carries social signals. A new expression marks its users as young, or as part of a group, and older speakers may react to the group as much as to the words.",
        "None of this means that anything goes. Every community has standards for particular settings, and knowing them is a real skill. A job application, a legal contract and a message to a friend call for different language, and mixing them up has consequences. The point is that 'standard' is a set of conventions for certain purposes, not a fixed truth that all other speech fails to reach.",
        "This matters in India especially, where many people move between several languages and varieties every day. Indian English has its own words and habits, some of which are now recorded in major dictionaries. Treating every difference from British or American usage as an error misunderstands how languages grow, though it remains wise to know which forms an international reader will expect in formal writing.",
        "For students preparing for interviews and placement tests, the practical lesson is balance. Learn the conventions that formal settings expect, because examiners and employers will judge by them. But there is no need to feel ashamed of how you speak at home or with friends. Being able to move between varieties, choosing the right one for the moment, is a sign of skill, not of confusion.",
    ), (
        Q("What is the main idea of the passage?",
          ("Languages are getting worse with each generation.",
           "All living languages change, and what feels like decay is mostly change seen from one moment's point of view.",
           "Indian English should replace British English.",
           "Slang should be banned from formal writing."), 1,
          "The real puzzle is not why languages change, but why the change so often feels like decay.", "main_idea",
          "The passage explains where change comes from and why it feels like decay; it never claims the language is actually getting worse."),
        Q("Which earlier sense of 'nice' does the writer use as an example of a shift in meaning?",
          ("Kind", "Foolish", "Generous", "Beautiful"), 1,
          "'Nice' once meant foolish", "detail", "The passage pairs the earlier meaning 'foolish' with 'nice' and 'full of awe' with 'awful'."),
        Q("Why might a familiar word start to annoy an older speaker when it becomes fashionable among students?",
          ("New expressions are always grammatically wrong.",
           "The expression signals membership of a younger group, so they may be reacting to the group as much as to the words.",
           "Older speakers cannot hear new words clearly.",
           "New expressions are usually borrowed from foreign languages."), 1,
          "older speakers may react to the group as much as to the words", "inference",
          "The fourth paragraph gives two reasons change feels like decay; this is the social one."),
        Q("The writer calls 'standard' English 'a set of conventions for certain purposes'. What does this mean?",
          ("Standard English is the only correct form of English.",
           "Standard English is the form agreed for particular settings, such as formal writing, not the only correct way to speak.",
           "Standard English is used only in law.",
           "Standard English changes every year."), 1,
          "'standard' is a set of conventions for certain purposes, not a fixed truth", "vocabulary",
          "The sentence contrasts 'conventions for certain purposes' with 'a fixed truth', and the paragraph's examples are different settings."),
        Q("What is the writer's attitude to the way students speak at home?",
          ("It should be corrected to match formal English.",
           "There is no need to be ashamed of it; moving between varieties is a skill.",
           "It will harm their interview performance.",
           "It is less valuable than formal English."), 1,
          "there is no need to feel ashamed of how you speak at home or with friends", "attitude",
          "The last paragraph asks students to learn formal conventions too, and calls moving between varieties a skill."),
    )),
)
