"""Reading drafts, batch F (2026-12-21). Not live until approved."""
from __future__ import annotations

from ..round_bank import Passage as P
from ..round_bank import Question as Q


def _t(*paragraphs: str) -> str:
    return "\n\n".join(paragraphs)


ITEMS: tuple[P, ...] = (
    P("rd_decoy", "The option nobody buys", _t(
        "Imagine a coffee shop offering three sizes: small for one hundred rupees, medium for one hundred and "
        "sixty, and large for one hundred and seventy. Suppose almost nobody buys the medium and the large "
        "holds twice as much coffee. Yet removing it from the menu would probably reduce the shop's sales of "
        "the large. The medium is not there to be bought. It is there to make the large look like a bargain, "
        "and it is known as a decoy.",
        "The trick works because people find it hard to judge value in isolation. Is a large coffee worth one "
        "hundred and seventy rupees? Few customers could say. But compared with a medium at one hundred and "
        "sixty, the large appears to offer more coffee per rupee, and that comparison is easy. The decoy "
        "replaces a hard question, 'is this worth it?', with an easy one, 'which of these is the better deal?'",
        "Decoys appear in many places once you start looking. Subscription plans often include a middle option that costs almost as much as the premium one but offers far less. Electronics shops display an expensive model next to the one they expect to sell, so that the second looks reasonable. Even a choice between two job roles can be shaped this way, when one is presented beside a clearly weaker alternative.",
        "What makes decoys effective is that they do not need to deceive anyone about facts. Every price on the menu is true. The influence comes entirely from the way the options are arranged. This makes decoys hard to object to, and also hard to notice, because the customer feels they have made a careful comparison and chosen well.",
        "There is a simple defence, though it takes discipline. Before comparing options with each other, decide what you actually need and what it is worth to you. If a small coffee is enough, the excellent value of the large is irrelevant. If a basic plan covers everything you use, the premium plan's features are not a saving, however well it compares with the middle option.",
        "Decoys also reveal something about how choices are designed more generally. Whoever arranges the options has influence over the outcome, even when every option is genuine and the chooser is free. This applies to menus and price lists, but also to the options a manager presents to a team, or the choices a website shows first. Arranging options is never quite neutral.",
        "For students who will one day design products, the lesson cuts both ways. It is useful to know how arrangement shapes choice, because every product presents options of some kind. But a business that relies on decoys to steer people towards what they do not need is trading long-term trust for short-term sales, and customers who notice tend not to return.",
    ), (
        Q("What is the passage mainly about?",
          ("Why coffee is overpriced.",
           "How an option that few people choose can steer them towards another, and how to resist it.",
           "Why shops should offer only one size.",
           "How to choose between two job roles."), 1,
          "It is there to make the large look like a bargain, and it is known as a decoy.", "main_idea",
          "The coffee is the opening example; the passage explains how decoys work, where they appear, and the defence against them."),
        Q("According to the passage, why does a decoy work?",
          ("Customers are misled about the prices.",
           "It replaces the hard question of what something is worth with the easy question of which option is the better deal.",
           "The decoy is cheaper than the other options.",
           "Customers like to buy the middle option."), 1,
          "The decoy replaces a hard question, 'is this worth it?', with an easy one, 'which of these is the "
          "better deal?'", "detail",
          "The second paragraph explains this; the fourth adds that every price is true, so nobody is misled about facts."),
        Q("What could explain a fall in large coffee sales if the shop removed the medium cup without changing "
          "other prices?",
          ("The large would cost more to produce.",
           "The large would lose the nearby price comparison that made it look attractive.",
           "Customers would no longer be able to choose a size.",
           "The shop would necessarily sell fewer small coffees."), 1,
          "It is there to make the large look like a bargain", "inference",
          "Removing the medium removes a flattering comparison even if the large coffee itself stays the same."),
        Q("Why are decoys 'hard to object to', according to the passage?",
          ("They are legal in every country.",
           "Every price is true, so nobody is deceived about facts; the influence comes only from the arrangement.",
           "Customers enjoy them.", "Only small shops use them."), 1,
          "Every price on the menu is true. The influence comes entirely from the way the options are arranged.", "detail",
          "There is no false claim to point at: the choice is shaped by arrangement alone, and the customer feels they chose carefully."),
        Q("A basic phone plan covers everything you use. A premium plan looks like great value next to a middle plan. What does the passage advise?",
          ("Take the premium plan, since it is the best value.",
           "Take the basic plan: the premium plan's value is irrelevant if you do not need its features.",
           "Take the middle plan as a compromise.",
           "Wait for the prices to fall."), 1,
          "If a basic plan covers everything you use, the premium plan's features are not a saving", "application",
          "The fifth paragraph's defence: decide what you need first, before comparing the options with each other."),
    )),
    P("rd_little_learning", "The trouble with a little learning", _t(
        "There is a familiar figure in many classrooms and offices: the person who has read one article on a "
        "subject and speaks about it with complete confidence, while those who have studied it for years hedge "
        "every sentence. It is tempting to put this down to personality. But it reflects something more general "
        "about how confidence and knowledge are related, and it can affect learners at different stages.",
        "The difficulty is that the skills needed to do something well are often the same skills needed to judge whether it has been done well. A beginner writing an essay may not see that its argument is weak, because seeing the weakness requires the very understanding the beginner lacks. Without that understanding, the essay looks fine, and confidence follows. The same is true of code, of a business plan or of a spoken answer in an interview: the gaps are invisible to the person who cannot yet see them.",
        "As knowledge grows, confidence can fall before it rises again. The learner begins to see how large the "
        "subject is, how many exceptions there are and how much experts still disagree. This middle stage can "
        "be discouraging, and some people give up during it, mistaking their new awareness of difficulty for a "
        "sign that they are getting worse.",
        "Experts, at the other end, sometimes err in the opposite direction. Because a task is easy for them, they assume it is easy for others, and they underestimate how much they know that beginners do not. This can make them poor teachers, skipping steps that seem obvious, and it can make them too modest about their own ability compared with others.",
        "The pattern has practical costs. A new team member who is confidently wrong may push a poor plan past more careful colleagues. A candidate who has learned a few interview answers may feel ready long before they are. And a capable student in the discouraging middle stage may underrate themselves and stop applying for opportunities they could win.",
        "Several habits can help learners check whether this pattern applies to them. Seeking feedback from "
        "people who know more is the most direct, because they can see the weaknesses we cannot. Testing "
        "ourselves on unfamiliar problems, rather than ones we have already practised, shows the real edges of "
        "our knowledge. And noticing the feeling of certainty, especially about a subject we have only just "
        "met, is a useful warning sign.",
        "It is worth remembering that the discomfort of realising how much you do not know is usually a sign of progress, not failure. The beginner who feels confident has not yet seen the size of the field. The learner who feels uncertain has. Confidence that returns after that stage, built on real understanding, is the kind worth having.",
    ), (
        Q("What is the passage mainly about?",
          ("Why beginners are arrogant.",
           "How confidence and actual knowledge can move in different directions as people learn.",
           "Why experts make poor teachers.",
           "How to write a strong essay."), 1,
          "As knowledge grows, confidence can fall before it rises again.", "main_idea",
          "The passage says this is more than personality, and covers beginners, the middle stage and experts; poor teaching is one example."),
        Q("According to the passage, why can a beginner fail to see that their essay's argument is weak?",
          ("They do not read it again.", "Seeing the weakness needs the very understanding the beginner lacks.",
           "Teachers do not point it out.", "The argument is actually strong."), 1,
          "seeing the weakness requires the very understanding the beginner lacks", "detail",
          "It is stated in the second paragraph."),
        Q("Why might a capable student in the 'middle stage' stop applying for opportunities?",
          ("They have become lazy.",
           "Their new awareness of how hard the subject is makes them underrate their own ability.",
           "They have become too confident to bother.",
           "Opportunities are only for experts."), 1,
          "mistaking their new awareness of difficulty for a sign that they are getting worse", "inference",
          "The third paragraph explains the discouraging middle stage, and the fifth gives this as one of its costs."),
        Q("Why does the writer mention experts who skip steps that seem obvious?",
          ("To show that experts underestimate how much they know that beginners do not.",
           "To criticise experts for being lazy.",
           "To argue that beginners should do the teaching.",
           "To show that the steps are unimportant."), 0,
          "they underestimate how much they know that beginners do not", "purpose",
          "The example illustrates the experts' error: what is easy for them seems easy for everyone."),
        Q("How does the writer see the discomfort of realising how much you do not know?",
          ("As a sign of failure.", "As usually a sign of progress.", "As something to avoid by studying less.",
           "As a feeling only beginners have."), 1,
          "the discomfort of realising how much you do not know is usually a sign of progress, not failure",
          "attitude", "The last paragraph says so directly: the uncertain learner has seen the size of the field."),
    )),
    P("rd_wrong_fears", "Why we fear the wrong things", _t(
        "After a plane crash makes the news, many people feel nervous about flying, even if they give little "
        "thought to the everyday risks of driving to the airport. A report of a shark sighting can make a "
        "swimmer more anxious than a familiar warning about strong currents, even without any information about "
        "their relative frequency. Our sense of risk, it seems, is not a careful calculation.",
        "One reason is that we judge how likely something is by how easily examples come to mind. Dramatic events are vivid and widely reported, so they are easy to recall, and their very vividness makes them feel common. Ordinary dangers that kill people quietly, one at a time, rarely make headlines, so they feel rarer than they are. Psychologists call this the availability heuristic.",
        "Control matters too. Many people feel safer driving than being driven, and safer in a car than in a plane, partly because they are in charge. A risk we choose and control feels smaller than one imposed on us, even when the numbers say otherwise. The same goes for familiarity: we tend to fear new technologies more than old habits that are far more harmful.",
        "These biases are not stupid. If a danger suddenly appears nearby, it can make sense to pay close "
        "attention to it before there is time to gather figures. The trouble is that modern news brings us "
        "vivid stories from all over the world, so accounts of rare events far away can reach us within "
        "minutes, and our sense of their frequency grows accordingly.",
        "Misjudging risk has real costs. Money and attention flow towards dramatic dangers while common ones go unaddressed. Individuals avoid useful activities out of fear while ignoring everyday habits, such as riding without a helmet, that matter far more. Organisations can fall into this too, protecting heavily against a rare, memorable failure while neglecting a routine one that happens every month. The memorable failure gets a committee; the routine one gets a shrug.",
        "Correcting for this does not mean ignoring feelings. It means pausing, when a risk feels large, to ask "
        "how common it actually is, and comparing it with the ordinary risks we accept without thought. Where "
        "numbers exist, they are worth looking up. Where they do not, it is better to acknowledge uncertainty "
        "than to treat a memorable incident as a reliable estimate. Over time, the habit makes our worries "
        "match the world a little more closely.",
        "For engineers and planners, the lesson is especially important. Systems should be designed around the failures that are likely, not only around the ones that make good stories. The dull, frequent problem that slowly wears down a service is often more dangerous to it than the dramatic one that everyone has prepared for.",
    ), (
        Q("What is the main idea of the passage?",
          ("Flying is the safest way to travel.",
           "Vividness, control and familiarity can distort our judgement of how common a danger is.",
           "News channels should stop reporting accidents.",
           "Engineers ignore common failures."), 1,
          "Our sense of risk, it seems, is not a careful calculation.", "main_idea",
          "Flying is only the opening example; the passage explains the biases behind our sense of risk and how to correct them."),
        Q("According to the passage, why do dramatic events feel more common than they are?",
          ("They happen more often than ordinary dangers.",
           "They are vivid and widely reported, so examples come to mind easily.",
           "Statistics overstate them.", "People enjoy hearing about them."), 1,
          "Dramatic events are vivid and widely reported, so they are easy to recall", "detail",
          "It is stated in the second paragraph."),
        Q("What distinction explains why a sensible reaction to a nearby threat can mislead someone reading the news?",
          ("They are usually correct today.",
           "An immediate threat may demand attention, but a vivid report from elsewhere does not establish local "
           "frequency.",
           "Statistics are unreliable.",
           "Dramatic events are the most dangerous ones."), 1,
          "modern news brings us vivid stories from all over the world, so accounts of rare events far away can "
          "reach us within minutes",
          "inference",
          "Urgency can explain why we pay attention. Distance and the choice of which stories to report make that "
          "attention an unreliable measure of local risk."),
        Q("What does the phrase 'kill people quietly, one at a time' suggest about ordinary dangers?",
          ("They are less deadly than dramatic ones.",
           "Their effects are spread out and attract less attention, so they may seem rarer than they are.",
           "They happen only at night.", "They affect only older people."), 1,
          "Ordinary dangers that kill people quietly, one at a time, rarely make headlines", "vocabulary",
          "'Quietly' and 'one at a time' explain why they rarely make headlines, and the sentence ends: they feel rarer than they are."),
        Q("An engineering team is planning how to protect a service. What would the writer advise?",
          ("Prepare only for the dramatic failures everyone remembers.",
           "Design around the failures that are likely, including dull, frequent ones.",
           "Ignore failures that have not happened yet.",
           "Copy whatever another company did after a famous outage."), 1,
          "Systems should be designed around the failures that are likely, not only around the ones that make good stories.",
          "application", "The last paragraph applies the passage's lesson to engineering."),
    )),
    P("rd_feedback", "Feedback that helps", _t(
        "Most people say they want feedback, and most people dread receiving it. The two are not contradictory. Useful feedback can change how we work for years; badly given feedback can sting for days and change nothing. The difference between the two rarely lies in how kind or harsh it is. It lies in how specific it is, when it arrives and what the person can do with it.",
        "Vague feedback is the most common failure. 'Your presentation was good' feels pleasant and teaches nothing. 'Your presentation was confusing' stings and teaches almost as little. Compare: 'The second slide had three charts and I couldn't tell which one mattered; when you explained the delivery numbers out loud, it became clear.' The listener now knows exactly what worked, what did not, and what to change.",
        "Specific feedback also feels less personal. 'You are disorganised' is a judgement about a person, and people defend themselves against judgements. 'The report didn't say what decision you needed from us until the last page' is an observation about a piece of work, and work can be changed. Describing what happened and its effect, rather than labelling the person, keeps the conversation on what can improve.",
        "Timing matters almost as much. Feedback given soon after an event is easier to connect to what actually happened, while the details are still fresh. Feedback saved up for a yearly review arrives when the moment has passed and the person can no longer remember the situation clearly, let alone use the advice in it. Short, frequent comments usually do more than long, rare ones.",
        "The amount also matters. A list of fifteen problems overwhelms, and the person is likely to fix none of them well. Choosing the one or two changes that would make the biggest difference, and saying them clearly, is more useful and more respectful. Other points can wait for another day, once the first changes have been made.",
        "Receiving feedback is a skill too. The natural response is to explain or defend, and sometimes explanation is needed. But the most useful first response is usually a question that makes the feedback more specific: 'Which part was confusing?' or 'What would you have expected to see first?' Such questions turn a vague comment into something usable, and they show that the person is listening.",
        "Interviews often end with an invitation to ask questions, and some candidates use it to ask how they could improve. Whether or not the interviewer answers in detail, the habit behind the question is valuable. People who seek specific feedback, and act on it, improve faster than those who wait to be told, because they turn every attempt into information about the next one.",
    ), (
        Q("What is the main point of the passage?",
          ("Feedback should always be kind.",
           "Feedback helps when it is specific, timely and focused, and receiving it well is also a skill.",
           "People should not ask for feedback.",
           "Yearly reviews are the best time for feedback."), 1,
          "It lies in how specific it is, when it arrives and what the person can do with it.", "main_idea",
          "The first paragraph says the difference rarely lies in kindness or harshness, and the fourth argues against saving feedback for a yearly review."),
        Q("According to the passage, what is wrong with saying 'Your presentation was good'?",
          ("It is rude.", "It feels pleasant but teaches nothing.", "It is too long.", "It is too specific."), 1,
          "'Your presentation was good' feels pleasant and teaches nothing.", "detail",
          "It is stated at the start of the second paragraph."),
        Q("Why might a writer receiving the comment 'You are disorganised' leave the report unchanged?",
          ("It is shorter.",
           "It judges the person, who is then likely to defend themselves rather than change the work.",
           "It is untrue.", "Reports are always well organised."), 1,
          "people defend themselves against judgements", "inference",
          "The third paragraph sets a judgement about a person against an observation about work, and work can be changed."),
        Q("Why does the writer advise choosing only one or two changes when giving feedback?",
          ("Managers do not have time for more.",
           "A long list overwhelms, so the person is likely to fix none of them well.",
           "Most work has only two problems.", "Feedback is expensive."), 1,
          "A list of fifteen problems overwhelms, and the person is likely to fix none of them well.", "detail",
          "It is stated in the fifth paragraph."),
        Q("A senior colleague says your design document was 'hard to follow'. What does the passage suggest you say first?",
          ("Explain why the document was written that way.",
           "Ask which part was hard to follow, or what they expected to see first.",
           "Thank them and change nothing.",
           "Ask another colleague whether they agree."), 1,
          "the most useful first response is usually a question that makes the feedback more specific", "application",
          "The sixth paragraph recommends a question that turns a vague comment into something usable."),
    )),
)
