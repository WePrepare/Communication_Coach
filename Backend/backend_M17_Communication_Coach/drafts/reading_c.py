"""Reading drafts, batch C (2026-12-21). Not live until approved."""
from __future__ import annotations

from ..round_bank import Passage as P
from ..round_bank import Question as Q


def _t(*paragraphs: str) -> str:
    return "\n\n".join(paragraphs)


ITEMS: tuple[P, ...] = (
    P("rd_owning", "Why we overvalue what we own", _t(
        "Imagine you are given a coffee mug at a college event. An hour later, someone offers to buy it. You "
        "might ask for noticeably more money to give up the mug than you would have paid to buy the same mug in "
        "a shop. Nothing about the mug has changed in that hour. What has changed is that it is now yours. "
        "Economists call this the endowment effect: we tend to value things more simply because we own them.",
        "Part of the explanation is that losses feel heavier than gains of the same size. Giving up the mug registers as a loss, while buying it would have been a gain, and the mind does not treat the two equally. Selling feels like losing something; buying feels like an optional extra. The same object therefore carries two prices in our heads, depending on which side of the trade we are on.",
        "Ownership also changes attention. Once something is ours, we notice its good points and build small stories around it: the chair we sat in through an exam season, the bike we learned to ride in traffic. These associations are real, but they belong to us, not to the object, and a buyer cannot be expected to pay for them.",
        "The effect shows up in places that matter more than mugs. People hold on to shares that have fallen, partly because selling would make a loss feel final. Homeowners often ask more for a flat than similar flats are fetching, and then wait months for a buyer who never comes. Companies keep projects alive long after they stop making sense, because shutting them down feels like giving something away.",
        "Sellers know this well, and many sales techniques work by giving customers a sense of ownership before "
        "they have made a final decision about keeping the product. Free trials, generous return policies and "
        "invitations to 'try it at home' all let people start to feel that a product is theirs. Handing it back "
        "then feels like a loss, and many people keep paying rather than face it.",
        "Knowing about the effect does not make it disappear, but it does suggest some useful questions. Before refusing to sell something, ask: if I did not own this, would I buy it at this price? Before keeping a subscription after its free month, ask whether you would sign up for it today. The questions are simple because they take ownership out of the picture.",
        "There is nothing wrong with valuing what we have; it is part of what makes possessions and places feel like home. The trouble starts only when the extra value we feel is mistaken for value in the object itself, and decisions about money, time or careers are made on that basis.",
    ), (
        Q("What is the passage mainly about?",
          ("Why mugs are given away at college events.",
           "Our tendency to value things more because we own them, and how it affects decisions.",
           "Why people should never sell their possessions.",
           "How sales teams trick customers into buying."), 1,
          "we tend to value things more simply because we own them", "main_idea",
          "The mug is only the opening example, sales techniques are one consequence among several, and the last paragraph says valuing what we have is not wrong in itself."),
        Q("According to the passage, why does giving up the mug feel different from buying it?",
          ("The mug's price has gone up.",
           "Giving it up registers as a loss, and losses feel heavier than gains of the same size.",
           "The buyer is offering too little.",
           "The mug was free."), 1,
          "losses feel heavier than gains of the same size. Giving up the mug registers as a loss, while buying "
          "it would have been a gain", "detail", "It is stated in the second paragraph."),
        Q("Why might a homeowner wait months for a buyer who never comes?",
          ("Flats are hard to sell in every city.",
           "She values the flat more because it is hers, and asks more than buyers pay for similar flats.",
           "She expects every delay to raise the market price.",
           "She bases her asking price entirely on recent sales."), 1,
          "Homeowners often ask more for a flat than similar flats are fetching", "inference",
          "The fourth paragraph gives this as an example of the endowment effect: the owner's price includes value only the owner feels."),
        Q("Why does the writer mention free trials and generous return policies?",
          ("To recommend them to shoppers.",
           "To show how sellers create a sense of ownership, so that returning the product feels like a loss.",
           "To explain how return policies are regulated.",
           "To criticise customers who return products."), 1,
          "Handing it back then feels like a loss", "purpose",
          "Both approaches let a customer start treating the item as their own while they can still give it back. "
          "Giving it up may then feel costly."),
        Q("Which question does the writer suggest asking before keeping a subscription after its free month?",
          ("How much did I enjoy the free month?",
           "Would I sign up for it today if I did not already have it?",
           "Can I find it cheaper elsewhere?",
           "How long will it take to cancel?"), 1,
          "ask whether you would sign up for it today", "detail",
          "The sixth paragraph's questions all take ownership out of the picture, and this is the one for subscriptions."),
    )),
    P("rd_peak_end", "How we remember an experience", _t(
        "If you ask someone how a long train journey went, their answer will rarely be an average of every minute. They will tell you about the stretch where the fan stopped working, or the moment the sun rose over the fields, and about how the journey ended. Our memory of an experience is not a recording. It is a summary, and the summary leans heavily on a few moments. Two people on the same train can carry home quite different journeys.",
        "Researchers who study this have noticed that two moments carry special weight: the most intense point "
        "of the experience, good or bad, and the end. A holiday with one wonderful evening and a smooth journey "
        "home tends to be remembered fondly, even if several days in the middle were dull. A pleasant meal that "
        "ends with a long wait for the bill may be remembered as worse than it was.",
        "Duration, surprisingly, matters much less than we would expect. A long experience is not remembered as proportionally better or worse than a short one of the same quality. When people compare two unpleasant experiences, they sometimes prefer the longer one if it ended more gently, because the ending shapes the memory so strongly.",
        "This has practical uses. A teacher who ends a difficult class with a short, solvable problem sends "
        "students away with a better memory of the subject. A shop that resolves a complaint generously at the "
        "end can leave a customer more loyal than a customer who never had a problem. A presentation that "
        "finishes with a clear, confident summary is remembered better than one that trails off into questions "
        "about the projector.",
        "Interviews follow the same pattern. Candidates often worry most about their weakest answer, but an interviewer's overall impression is shaped strongly by the high point of the conversation and by how it closed. A thoughtful question asked at the end, or a crisp summary of why the candidate fits the role, can shift how the whole interview is remembered.",
        "There is a caution here. Designing only for the peak and the end can become a way of hiding a poor "
        "experience in the middle. A hospital that serves a good meal on the day of discharge has not thereby "
        "repaired any lapses in care earlier in the stay. The useful lesson is not to neglect the rest, but to "
        "stop ignoring the ending, which is so often an afterthought. The middle still matters to the people "
        "living through it.",
        "For our own lives, the idea offers some comfort. A bad day can still be closed well, with a walk, a conversation or a small task finished, and that close will colour how the day is remembered. We cannot edit what happened, but we have more say than we think over the part that memory keeps.",
    ), (
        Q("What does the passage mainly argue?",
          ("Long experiences are remembered as better than short ones.",
           "We remember an experience largely by its most intense moment and its end, which has practical uses.",
           "Long train journeys are uncomfortable.",
           "Interviewers forget most of what candidates say."), 1,
          "two moments carry special weight: the most intense point of the experience, good or bad, and the end",
          "main_idea",
          "The high or low point and the ending receive special weight in memory. Duration alone does not "
          "determine the judgement."),
        Q("According to the passage, how much does the length of an experience affect how it is remembered?",
          ("It is the most important factor.", "It matters much less than we would expect.",
           "Only short experiences are remembered.", "It matters only for unpleasant experiences."), 1,
          "Duration, surprisingly, matters much less than we would expect.", "detail",
          "It is stated at the start of the third paragraph."),
        Q("Why might a customer whose complaint was resolved generously become more loyal than one who never had a problem?",
          ("Customers enjoy complaining.",
           "The generous resolution can stand out as both a high point and a good ending.",
           "Loyal customers are given discounts.",
           "The shop apologised many times."), 1,
          "A shop that resolves a complaint generously at the end can leave a customer more loyal", "inference",
          "The resolution supplies both moments the second paragraph says memory leans on: an intense point and the end."),
        Q("Why does the writer mention the hospital that serves a good meal on the day of discharge?",
          ("To praise hospital food.",
           "To warn that improving only the peak and the end can hide a poor experience in the middle.",
           "To show that patients remember meals best.",
           "To suggest that hospitals should discharge patients sooner."), 1,
          "Designing only for the peak and the end can become a way of hiding a poor experience in the middle.",
          "purpose", "The example follows the caution directly: the meal improves the memory, not the care."),
        Q("A candidate has given a strong example but stumbled on a later question. Which closing move best "
          "applies the passage's advice?",
          ("Apologise for the weakest answer.",
           "Ask a thoughtful question or give a crisp summary of why they fit the role.",
           "Make every answer as long as possible.",
           "Talk about the journey to the interview."), 1,
          "A thoughtful question asked at the end, or a crisp summary of why the candidate fits the role",
          "application", "The fifth paragraph says how an interview closes shapes how it is remembered."),
    )),
    P("rd_free_apps", "What a free app costs", _t(
        "Many of the most useful apps on a phone cost nothing to download. Maps, email, social media, games, "
        "even some study tools are free at the point of use. Yet even a small service can need people to "
        "maintain it and computers to keep it running. Someone is paying for all of it. Understanding who pays, "
        "and with what, is one of the more useful things a careful user can learn.",
        "One common answer is advertising. An ad-funded app earns money by showing advertisements, and "
        "advertisers pay more when the advertisements reach the right people. That is why many free services "
        "collect information about what their users search for, watch, buy and where they go. The more "
        "precisely a service can describe its users, the more an advertiser will pay to reach them.",
        "One blunt way of putting it is to say that the service offers its audience for sale. The phrase "
        "exaggerates, since users get real value in return, but it points at something true. In an "
        "advertising-funded service, the customer who pays is the advertiser. What the advertiser buys is a "
        "chance to reach particular users, selected using information about them, and the service is designed "
        "with that in mind.",
        "That design has consequences. A service paid for by attention has a reason to keep users on it as long as possible, with endless feeds, notifications and videos that start playing on their own. Features that would help a user leave sooner, such as a feed that simply ends, are rarely added, because they work against the way the service earns money.",
        "Not every free app works this way. Some are paid for by a smaller number of users who buy a premium "
        "version, with the free version acting as a sample. Some are run by volunteers or funded by grants. "
        "Some are offered by a company to make its other products more attractive. Each model creates its own "
        "pressures, even when the people behind it have generous intentions. Knowing which model an app uses "
        "helps explain many of its design choices.",
        "None of this means free apps should be avoided. They have made maps, communication and information available to people who could never have paid for them, which is a remarkable thing. The point is to use them with open eyes: to check what an app asks permission to see, to notice when a design is pulling at attention, and to decide deliberately how much time a service deserves.",
        "For students who will build products, the lesson runs the other way. The way a product earns money quietly shapes almost every design decision inside it. Choosing a business model is therefore not only a commercial decision but an ethical one, and it is worth making as carefully as any choice of technology.",
    ), (
        Q("What is the main point of the passage?",
          ("Free apps are harmful and should be deleted.",
           "Free apps are paid for in other ways, often with users' attention and data, and this shapes how they are designed.",
           "Advertising is the only way apps can earn money.",
           "Students should build only paid apps."), 1,
          "What the advertiser buys is a chance to reach particular users, selected using information about them, "
          "and the service is designed with that in mind.", "main_idea",
          "The passage explains who pays and how that shapes design. The fifth paragraph lists other models, and the sixth says free apps should not be avoided."),
        Q("According to the passage, why do advertising-funded services collect information about their users?",
          ("To fix bugs faster.", "Advertisers pay more to reach users who are precisely described.",
           "The law requires it.", "To make the app load faster."), 1,
          "The more precisely a service can describe its users, the more an advertiser will pay to reach them.",
          "detail", "It is stated at the end of the second paragraph."),
        Q("Why might an advertising-funded app resist a proposal to display a clear stopping point after ten posts?",
          ("They are hard to build.",
           "They would help users leave sooner, which works against how the service earns money.",
           "Users do not want them.",
           "Advertisers ask for longer videos."), 1,
          "A service paid for by attention has a reason to keep users on it as long as possible", "inference",
          "A service paid for by attention earns more the longer users stay, so a feature that helps them leave costs it money."),
        Q("How does the writer treat the suggestion that a service 'offers its audience for sale'?",
          ("As completely accurate.", "As an exaggeration that still points at something true.",
           "As false and misleading.", "As a joke with no meaning."), 1,
          "The phrase exaggerates, since users get real value in return, but it points at something true.",
          "attitude", "The writer qualifies the phrase in the same sentence, then explains the part that is true."),
        Q("Following the writer's advice, what should a careful user do with a new free app?",
          ("Never install it.",
           "Check what it asks permission to see, and decide deliberately how much time to give it.",
           "Pay for the premium version at once.",
           "Use it only at night."), 1,
          "to check what an app asks permission to see, to notice when a design is pulling at attention, and to "
          "decide deliberately how much time a service deserves", "application",
          "This is the sixth paragraph's advice for using free apps 'with open eyes'; the same paragraph rules out avoiding them."),
    )),
    P("rd_teaching", "Learning by teaching", _t(
        "Students who have helped a friend before an exam often notice something odd: they understood the topic better after explaining it than before. Teaching seems to teach the teacher. This is more than a pleasant feeling. Explaining an idea to someone else forces a kind of thinking that reading and listening rarely demand, and it leaves the explainer with a firmer grasp of the material.",
        "Part of the benefit comes before the teaching even starts. People who expect to teach a topic tend to study it differently from those who expect only to be tested. They look for the structure of the idea, the main points and how they connect, because they know they will have to present it in order. Preparing to explain is already a more active way of learning. Even planning an explanation sorts what matters from what does not.",
        "The rest comes during the explanation. A listener who looks puzzled, or asks 'but why?', exposes gaps the explainer had not noticed. To answer, the explainer must find another route: a new example, a simpler comparison, a step that had been skipped. Each new route ties the idea to more of what they already know, which makes it easier to recall later.",
        "The listener does not need to be an expert, and often learns more from a fellow student than from a teacher. Someone who learned the idea recently remembers what was confusing about it, and is more likely to explain the step a teacher would take for granted. This is one reason why study groups, when they work, work so well.",
        "Teaching also changes motivation. A student who has agreed to explain a topic to a friend tomorrow has a reason to understand it properly today, rather than just well enough to recognise it. The sense of responsibility for someone else's understanding can push harder than a distant exam. It also makes gaps harder to ignore, because a friend's blank look is more persuasive than a private feeling that something is unclear.",
        "The method has limits. Teaching something wrongly spreads the error, and a confident explainer can convince a listener of a mistake. An explanation is a good test of understanding only if the explainer checks it afterwards, against a book, a teacher or a working example. And explaining takes time that some topics, especially those built on practice, may not repay.",
        "Still, for most of what students need to understand rather than merely memorise, it is one of the best methods available, and it costs nothing. Explaining a concept to a classmate, recording a short explanation for oneself, or simply talking through a solution aloud before an interview all draw on the same effect: the mind learns most when it has to make itself understood.",
    ), (
        Q("What is the passage mainly about?",
          ("Why teachers should be replaced by students.",
           "How explaining something to others deepens the explainer's own understanding.",
           "Why study groups always work.",
           "How to prepare for an exam in a week."), 1,
          "Teaching seems to teach the teacher.", "main_idea",
          "The passage gives the reasons and the limits of learning by teaching. It says study groups work 'when they work', so 'always' is wrong."),
        Q("According to the passage, how do people who expect to teach a topic study it?",
          ("They memorise it word for word.", "They look for its structure: the main points and how they connect.",
           "They study it less carefully.", "They read only a summary."), 1,
          "They look for the structure of the idea, the main points and how they connect", "detail",
          "It is stated in the second paragraph."),
        Q("A lecturer and a peer tutor both know the material. Why might the tutor anticipate a beginner's "
          "difficulty sooner?",
          ("Classmates know more than teachers.",
           "A classmate who learned the idea recently remembers what was confusing and explains steps a teacher might skip.",
           "Teachers do not like questions.",
           "Classmates speak more slowly."), 1,
          "Someone who learned the idea recently remembers what was confusing about it, and is more likely to "
          "explain the step a teacher would take for granted.", "inference",
          "The fourth paragraph says the recent learner remembers the confusion and is more likely to explain the step a teacher takes for granted."),
        Q("What is the writer's view of teaching as a way to learn?",
          ("It works for every subject without limits.",
           "It is very effective for understanding, as long as the explanation is checked and the topic suits it.",
           "It is too risky, because errors spread.",
           "It is useful only for teachers."), 1,
          "An explanation is a good test of understanding only if the explainer checks it afterwards", "attitude",
          "The sixth paragraph sets out the limits, and the seventh still calls it one of the best methods available."),
        Q("A student wants to use the passage's idea to prepare for an interview. Which would help most?",
          ("Reading model answers many times.",
           "Talking through solutions aloud, then checking them against a reliable source.",
           "Memorising definitions.",
           "Avoiding topics that are hard to explain."), 1,
          "talking through a solution aloud before an interview", "application",
          "It uses the passage's method and its warning: explain aloud, then check the explanation afterwards."),
    )),
)
