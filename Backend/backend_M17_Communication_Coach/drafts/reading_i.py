"""Reading drafts, batch I (2026-12-21). Not live until approved."""
from __future__ import annotations

from ..round_bank import Passage as P
from ..round_bank import Question as Q


def _t(*paragraphs: str) -> str:
    return "\n\n".join(paragraphs)


ITEMS: tuple[P, ...] = (
    P("rd_forecast", "What a chance of rain means", _t(
        "Imagine a forecast for a particular town square over the next day. It gives a sixty per cent chance of "
        "measurable rain at that spot. Such a forecast is easy to misread. Some think it means rain will fall "
        "over sixty per cent of the area; others, that it will rain for sixty per cent of the day. Neither is "
        "right. It means that, on days with conditions like tomorrow's, rain falls at a given place about six "
        "times out of ten.",
        "Forecasts are built this way because the atmosphere cannot be predicted exactly. Forecasters run "
        "computer models of the weather many times, each starting from slightly different measurements, because "
        "the measurements themselves are never perfect. A spread of outcomes helps forecasters judge the "
        "uncertainty in their starting assumptions. The percentage is an honest summary of that uncertainty.",
        "People often judge a forecast unfairly. If it said sixty per cent and the day stayed dry, they say the forecast was wrong. But a sixty per cent chance means it will stay dry on about four days out of ten that look like this one. A single dry day cannot show that the forecast was wrong, any more than a single coin landing on heads shows that the coin is unfair.",
        "The right way to judge a forecaster is over many forecasts. If, across all the days they gave sixty "
        "per cent, it rained on roughly six in ten, the forecaster is well calibrated, for this particular "
        "probability, though other percentages still need checking. If it rained on only three in ten, they are "
        "overstating the risk. This kind of checking is how weather services improve their models year after "
        "year.",
        "Useful decisions come from combining the chance with the cost of being wrong. A twenty per cent chance of rain may not justify carrying an umbrella on a short walk, but it may well justify moving a wedding out of an open field. The same chance leads to different actions because the consequences differ. A forecast gives the odds; the person deciding must supply the stakes.",
        "This way of thinking is useful far beyond weather. Doctors describe the chance that a treatment will work, engineers estimate the chance that a part will fail, and project managers judge the chance that a deadline will slip. In each case, a single outcome says little about whether the estimate was good, and a sensible decision weighs the chance against what is at risk.",
        "Interviewers sometimes test exactly this. A question such as 'how confident are you in this design?' or 'what could make this plan fail?' invites the candidate to think in probabilities rather than certainties. Candidates who can say 'this is likely to work, but here is the main risk and what I would do about it' show a maturity that a confident 'it will definitely work' does not.",
    ), (
        Q("What is the passage mainly about?",
          ("Why weather forecasts are usually wrong.",
           "What a stated chance of rain means, how to judge forecasts fairly, and how to decide using chances.",
           "How computers predict the weather exactly.",
           "Why weddings should not be held outdoors."), 1,
          "It means that, on days with conditions like tomorrow's, rain falls at a given place about six times out of ten.",
          "main_idea",
          "The passage explains the meaning, then fair judging (third and fourth paragraphs), then deciding with chances; the second paragraph says weather cannot be predicted exactly."),
        Q("According to the passage, why do forecasters run their models many times?",
          ("To save money.",
           "The measurements are never perfect, so each run starts from slightly different ones.",
           "Computers often crash.", "To produce a separate forecast for each city."), 1,
          "each starting from slightly different measurements, because the measurements themselves are never perfect",
          "detail", "It is stated in the second paragraph."),
        Q("Two forecasters each give rain a sixty per cent chance for a day that stays dry. What can we conclude "
          "about their reliability?",
          ("Both forecasters consistently overestimate rain.",
           "We cannot judge either forecaster's calibration on that one outcome.",
           "Their forecasts must be equally reliable over time.",
           "Both should predict rain for the next day."), 1,
          "A single dry day cannot show that the forecast was wrong", "inference",
          "Sixty per cent leaves four days in ten dry; only many forecasts together can show whether the numbers were right."),
        Q("What does it mean that a forecaster is 'well calibrated'?",
          ("Their instruments are new.",
           "Over many forecasts, their stated chances match how often the event actually happens.",
           "They are never wrong.", "They give the same forecast every day."), 1,
          "If, across all the days they gave sixty per cent, it rained on roughly six in ten, the forecaster is well calibrated",
          "vocabulary", "The fourth paragraph defines the term by its test."),
        Q("There is a twenty per cent chance of rain. Which decision best follows the passage's advice?",
          ("Cancel every outdoor plan, since rain is possible.",
           "Weigh the chance against the cost of being wrong: skip the umbrella on a short walk, but reconsider an expensive open-air event.",
           "Ignore the forecast, since twenty per cent is small.",
           "Wait until the forecast says zero per cent."), 1,
          "A forecast gives the odds; the person deciding must supply the stakes.", "application",
          "The fifth paragraph uses this very chance to show that the same odds lead to different actions."),
    )),
    P("rd_qwerty", "Why the keyboard looks the way it does", _t(
        "On many English-language keyboards the top row of letters starts with Q, W, E, R, T and Y. Few people "
        "have ever asked why. Whether that arrangement is the easiest to learn or the fastest to type on is "
        "disputed. It is simply very widely used, and that turns out to be the most important fact about it.",
        "The layout dates from the early days of mechanical typewriters in the nineteenth century. It is often said that the letters were arranged to slow typists down so the machines would not jam, though historians disagree about how true this is. What is clear is that the arrangement was settled for the machines and needs of that time, not for the computers and phones on which most typing now happens.",
        "Other layouts have been designed since, some arranged so that the most common letters sit under the "
        "strongest fingers. Their supporters claim they are more comfortable and somewhat faster. Yet they have "
        "never come close to replacing the familiar arrangement. One reason is that switching has costs even "
        "for someone who prefers the alternative.",
        "Consider what a switch would require. Millions of people have spent years learning to type without "
        "looking, and those familiar finger movements would not transfer unchanged to a new arrangement. Every "
        "shared computer in an office or library would need to suit everyone at once. A software setting can "
        "change what the keys type, but the printed labels may still show the old arrangement. Training "
        "materials and shared equipment would have to accommodate users with different habits. Even in a single "
        "office, colleagues might switch desks several times a week.",
        "Economists call this kind of situation path dependence: a choice made early, for reasons that may no longer matter, shapes what is possible later because so much gets built on top of it. Once enough people, machines and habits depend on a standard, its value comes less from its own design than from the fact that everybody already uses it. Being shared becomes its greatest strength.",
        "Path dependence appears in many places. Railway lines in some countries run on different track widths because of decisions taken generations ago, making it hard for trains to cross from one network to another. Old software systems remain in use in banks and governments because replacing them would disturb everything connected to them. Early choices cast long shadows.",
        "For engineers designing anything that others will build on, from a data format to a programming interface, the lesson is sobering. A decision that seems small and temporary today may still be in use decades later, long after its original reasons have been forgotten. Choosing carefully at the start is far cheaper than trying to change course once a whole system depends on the choice.",
    ), (
        Q("What is the main idea of the passage?",
          ("The familiar keyboard layout is the fastest way to type.",
           "An early choice can stay in use long after its reasons have gone, because so much comes to depend on it.",
           "Typewriters were badly designed.",
           "Everyone should learn a new keyboard layout."), 1,
          "a choice made early, for reasons that may no longer matter, shapes what is possible later because so much gets built on top of it",
          "main_idea", "The keyboard is the main example; the passage is about path dependence, with railways and software as further cases."),
        Q("According to the passage, what do historians disagree about?",
          ("When the typewriter was invented.",
           "Whether the letters were arranged to stop the machines from jamming.",
           "Who invented the keyboard.", "How many people use the layout."), 1,
          "It is often said that the letters were arranged to slow typists down so the machines would not jam, "
          "though historians disagree about how true this is.", "detail",
          "The second paragraph reports the jamming story and the disagreement about it."),
        Q("Why might even an office that can switch layouts with a software setting retain its current layout?",
          ("The newer layouts are much worse.",
           "Staff have learned particular movements and shared keyboards may show conflicting labels.",
           "Keyboards cannot be manufactured differently.",
           "The law forbids other layouts."), 1,
          "A software setting can change what the keys type, but the printed labels may still show the old arrangement.", "inference",
          "Changing the setting does not retrain users or change printed labels, so switching can still disrupt work."),
        Q("What does 'being shared becomes its greatest strength' mean?",
          ("The layout is best because many people own keyboards.",
           "The layout's value now comes mainly from everyone already using it, not from its design.",
           "Keyboards are often shared in offices.",
           "The layout was designed by a group."), 1,
          "its value comes less from its own design than from the fact that everybody already uses it", "vocabulary",
          "The sentence before it explains the phrase."),
        Q("A team is designing a data format that other companies will build on. What would the writer advise?",
          ("Choose quickly and change it later if needed.",
           "Choose carefully now, since the format may stay in use for decades and be costly to change.",
           "Optimise only for the first company that will use it.",
           "Let each company use its own format."), 1,
          "Choosing carefully at the start is far cheaper than trying to change course once a whole system depends on the choice.",
          "application", "The last paragraph names data formats as exactly this kind of choice."),
    )),
    P("rd_multitasking", "The myth of multitasking", _t(
        "Many students study with a phone beside the book, a chat window open and music playing, and feel that "
        "they are getting several things done at once. It certainly feels efficient. But for tasks that need "
        "thought, it is often difficult to keep attention on both activities at once. What feels like "
        "multitasking is usually rapid switching, and each switch has a cost that is easy to miss.",
        "When attention moves from one task to another, it takes time to settle. The mind has to recall where it was, what it was trying to do and what the next step was. For a simple task this takes a moment; for a hard problem, such as a proof or a tricky piece of code, it can take several minutes to rebuild the chain of thought. A quick look at a message can cost far more time than the look itself.",
        "There is also a cost in quality. Work done in short fragments tends to be shallower, because deep understanding depends on holding several ideas in mind at once and seeing how they connect. Each interruption scatters those ideas, and the student returns to the start of the reasoning rather than its middle. Errors become more likely, and the most difficult parts of a subject are the ones that suffer most.",
        "Some combinations do work. People can walk and talk, or listen to music while doing a routine task, because one of the activities needs little attention. The trouble arises when both tasks demand thought: reading while following a conversation, or writing while answering messages. Then the two compete for the same limited attention, and both are done worse than either would be alone.",
        "Oddly, people who switch tasks often believe they are especially good at it. The feeling of being busy "
        "is mistaken for being productive, and the small rewards of each new message keep the habit going. A "
        "student who has been busy all afternoon may find that very little of the hardest problem is actually "
        "finished, despite having cleared every message.",
        "The practical alternative is to batch similar tasks and protect blocks of focused time. Reading or problem-solving can be done in uninterrupted sessions of thirty to ninety minutes, with the phone in another room and notifications off. Messages can be answered together at set times. The total time spent may be the same, but far less of it is lost to the cost of starting again.",
        "This habit matters beyond study. Many jobs that graduates enter are full of interruptions, from chat messages to meetings, and the people who produce the most careful work are often those who guard some part of their day from them. Learning to focus deeply is not an old-fashioned skill. It is becoming rarer, and therefore more valuable.",
    ), (
        Q("What is the main point of the passage?",
          ("Students should never listen to music.",
           "Switching between demanding tasks can cost time and quality, so focused blocks can work better.",
           "Phones should be banned in colleges.",
           "Some people are naturally good at multitasking."), 1,
          "What feels like multitasking is usually rapid switching, and each switch has a cost that is easy to miss.",
          "main_idea",
          "Switching requires rebuilding a line of thought. Routine activities are a contrast, and protected "
          "study blocks reduce repeated restarts."),
        Q("According to the passage, which combination of activities can work?",
          ("Reading while following a conversation.", "Writing while answering messages.",
           "Listening to music while doing a routine task.", "Solving a proof while chatting."), 2,
          "listen to music while doing a routine task", "detail",
          "The fourth paragraph says it works because one of the activities needs little attention; the others pair two tasks that both need thought."),
        Q("Why might the same brief interruption cost more during a proof than during a routine filing task?",
          ("Messages are usually long.",
           "After the look, the mind has to rebuild its chain of thought, which can take minutes for a hard problem.",
           "Phones are slow to unlock.", "Replies take a long time to write."), 1,
          "it can take several minutes to rebuild the chain of thought", "inference",
          "The cost is not the look but the return: settling back into a hard problem."),
        Q("What is the writer's attitude to the ability to focus deeply?",
          ("It is an old-fashioned skill.", "It is becoming rarer, and therefore more valuable.",
           "It is useful only for students.", "It cannot be learned."), 1,
          "It is becoming rarer, and therefore more valuable.", "attitude",
          "The last paragraph rejects 'old-fashioned' outright and calls it 'learning', so it can be learned."),
        Q("A student wants to follow the passage's advice while preparing for exams. What should she do?",
          ("Keep her phone beside her and reply to messages at once.",
           "Study in uninterrupted blocks with notifications off, and answer messages together at set times.",
           "Study two subjects at the same time.",
           "Study only late at night."), 1,
          "Reading or problem-solving can be done in uninterrupted sessions of thirty to ninety minutes, with the "
          "phone in another room and notifications off. Messages can be answered together at set times.", "application",
          "This is the sixth paragraph's practical alternative."),
    )),
    P("rd_passwords", "Why we reuse passwords", _t(
        "Security experts have repeated the same advice for years: use a different, strong password for every "
        "account. Many people know this advice yet still use the same few passwords everywhere, often "
        "variations on a name, a date or a favourite word. It is tempting to call this carelessness, but it is "
        "better understood as a reasonable response to an unreasonable demand.",
        "One student may have dozens of accounts, for email, banking, shopping, college portals, games and "
        "countless apps. Remembering a different, random password for each is beyond almost anyone's memory. "
        "Faced with an impossible task, people do what humans always do: they find a shortcut. Reusing a "
        "password is that shortcut, and it saves real effort every single day. The cost, when it comes, arrives "
        "later and somewhere else, which makes it easy to ignore.",
        "The danger lies in how one leak spreads. When a website is hacked, its list of usernames and passwords "
        "may be published or sold. Attackers then try those same combinations on other services, such as email "
        "and banking, putting other accounts that share those details at risk. A password reused on a small, "
        "poorly protected website can open the door to an important account elsewhere.",
        "This is why the important accounts matter most. An email account is especially valuable to an "
        "attacker, because it is usually where password reset links are sent. Access to a mailbox may therefore "
        "put other accounts linked to it at risk. Protecting it with a unique password and a second step of "
        "verification, such as a code sent to a phone, removes a large share of the risk.",
        "Password managers offer a practical way out. They generate a strong, different password for each account, store them securely and fill them in automatically, so that the user needs to remember only one strong master password. They are not perfect, and they concentrate risk in one place, but for most people they are far safer than reusing a handful of familiar words.",
        "The wider lesson is about designing for real people. A security rule that ignores how people actually behave will be quietly broken, and the system will be less safe than it appears. Better designs make the safe choice the easy one: login methods that do not depend on memory, sensible defaults, and warnings that explain the real risk rather than simply forbidding things.",
        "For students who will build software, this is worth remembering. It is easy to blame users for weak security. It is more useful to ask why the secure path was harder than the insecure one, and how to change that. Most people will choose safety if it costs them little; they will choose convenience whenever safety costs them a lot.",
    ), (
        Q("What is the main idea of the passage?",
          ("People who reuse passwords are careless.",
           "Reusing passwords is an understandable shortcut with real dangers, and good security makes the safe choice the easy one.",
           "Password managers are perfectly safe.",
           "Email accounts should be closed."), 1,
          "it is better understood as a reasonable response to an unreasonable demand", "main_idea",
          "The passage rejects 'carelessness' in its first paragraph, and the fifth says password managers are not perfect."),
        Q("According to the passage, why is an email account especially valuable to an attacker?",
          ("It contains photos.", "It is usually where password reset links are sent.",
           "It is usually the oldest account.", "It is linked to games."), 1,
          "it is usually where password reset links are sent", "detail", "It is stated in the fourth paragraph."),
        Q("Why does a student benefit from giving the college portal and email account different passwords?",
          ("It prevents the college portal from ever losing data.",
           "A password exposed by one service would not also be the password for the other.",
           "It eliminates the need to protect the email account.",
           "It makes the student's email address private."), 1,
          "Attackers then try those same combinations on other services", "inference",
          "The danger described depends on reusing the same details. A unique password limits the impact of a "
          "leak at another site."),
        Q("What is the writer's view of password managers?",
          ("They are useless.",
           "They are not perfect, but for most people far safer than reusing familiar passwords.",
           "They are the only safe choice, and only for experts.",
           "They should be banned because they concentrate risk."), 1,
          "They are not perfect, and they concentrate risk in one place, but for most people they are far safer "
          "than reusing a handful of familiar words.",
          "attitude", "The writer names the drawback and still recommends them as a practical way out."),
        Q("A software team finds that users keep choosing weak passwords. What would the writer advise the team to ask?",
          ("How to punish users who choose weak passwords.",
           "Why the secure path was harder than the insecure one, and how to make it easier.",
           "How to add more rules about password length.",
           "Whether users should be blamed publicly."), 1,
          "It is more useful to ask why the secure path was harder than the insecure one", "application",
          "The last paragraph turns the lesson to software builders: blaming users is easy, redesigning the path is useful."),
    )),
)
