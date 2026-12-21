"""Reading drafts, batch A (2026-12-21). Not live until approved."""
from __future__ import annotations

from ..round_bank import Passage as P
from ..round_bank import Question as Q


def _t(*paragraphs: str) -> str:
    return "\n\n".join(paragraphs)


ITEMS: tuple[P, ...] = (
    P("rd_queues", "Why waiting feels longer than it is", _t(
        "Anyone who has stood in a long line at a railway counter knows that ten minutes of waiting can feel like half an hour. The clock says one thing and the mind says another. This gap is not a sign of impatience or weakness. It follows from how attention works, and once it is understood, it can be managed, both by the people who wait and by the organisations that make them wait.",
        "The first thing that stretches time is having nothing to do. When the mind is occupied, it pays little "
        "attention to the passing minutes; when it is empty, it watches them closely. This is one way that "
        "shops and screens can help passengers along the route to the baggage belt, just as newspapers can "
        "occupy visitors near an office reception desk. The wait is no shorter, but less of it is noticed.",
        "Uncertainty is the second. A wait of unknown length feels longer than a wait of the same length that "
        "has been announced. A passenger told that the train is twenty minutes late can plan around those "
        "twenty minutes, buy tea or make a call. A passenger told nothing keeps checking the board, and every "
        "check renews the sense of being stuck. A simple display showing how many people are ahead in a queue "
        "can make the remaining wait easier to judge.",
        "Fairness matters as much as length. People will accept a long wait if everyone is treated alike, and they will resent a short one if someone pushes past them. A single queue that feeds several counters is often preferred to separate lines for each counter, even when it looks longer, because nobody can end up in the slow line by bad luck. What irritates people is not only time lost but the feeling that the loss was unfair.",
        "There is also the question of whether the service has begun. Waiting before a service starts feels "
        "longer than waiting during it. A clinic that takes a patient's details and blood pressure soon after "
        "arrival, even if the doctor is still busy, changes the experience: the patient now feels that "
        "something is happening. The total time may be the same, yet complaints may fall.",
        "Even the way a wait ends affects how it is remembered. A queue that moves steadily feels shorter than one that stands still and then lurches forward, though both take the same time in total. People also judge a whole wait partly by its last few minutes, so a smooth finish can soften the memory of a slow start.",
        "None of this is a trick to excuse slow service. An organisation that only manages how waiting feels, while doing nothing about how long it lasts, will eventually be found out. But for the many waits that cannot be removed, small choices about information, fairness and occupation make a real difference. And for the person in the queue, knowing why the minutes drag is itself a small relief.",
    ), (
        Q("What is the passage mainly about?",
          ("Why railway counters are slow.",
           "Why waits feel longer or shorter than they are, and what can change that feeling.",
           "How organisations can avoid ever making people wait.",
           "Why impatient people complain more than others."), 1,
          "It follows from how attention works, and once it is understood, it can be managed", "main_idea",
          "The passage names what stretches a wait (nothing to do, not knowing, unfairness, not having started) and ends on what helps. It says the gap is not impatience, and that some waits cannot be removed, which rules out the other options."),
        Q("According to the passage, why might a single queue feeding several counters be preferred?",
          ("It is always shorter.", "Nobody can end up in the slow line by bad luck.", "It needs fewer staff.",
           "People can sit down while they wait."), 1,
          "nobody can end up in the slow line by bad luck", "detail",
          "It is stated in the fourth paragraph, which even adds that the single queue may look longer."),
        Q("Which change would most likely reassure patients even if a hospital cannot shorten the total wait?",
          ("Taking the clock off the waiting-room wall.",
           "Taking initial details soon after arrival and giving a clear place in the queue.",
           "Letting regular patients go ahead of new ones.",
           "Asking patients to arrive earlier."), 1,
          "Waiting before a service starts feels longer than waiting during it.", "inference",
          "It combines two things the passage says help: the service beginning early (the clinic example) and knowing how much is left. Letting some patients go first breaks the fairness the fourth paragraph describes."),
        Q("In the third paragraph, what does 'every check renews the sense of being stuck' suggest?",
          ("Each look at the board reminds the passenger of the wait and makes it feel longer.",
           "The passenger's ticket has to be checked again.",
           "The board is updated every few minutes.",
           "The passenger decides to leave the station."), 0,
          "every check renews the sense of being stuck", "vocabulary",
          "'Renews' means starts again: each glance at the board brings the feeling of waiting back, which is how not knowing stretches time."),
        Q("What is the writer's view of organisations that make waiting feel shorter?",
          ("It is a trick that should be banned.",
           "It helps with waits that cannot be removed, but is no excuse for not shortening those that can.",
           "It is all that most organisations need to do.",
           "It only works at airports."), 1,
          "None of this is a trick to excuse slow service.", "attitude",
          "The last paragraph warns against managing only the feeling, and says the small choices matter for waits that cannot be removed."),
    )),
    P("rd_defaults", "The quiet power of the default option", _t(
        "When a new phone asks whether to share usage data, many people tap whatever button is already "
        "highlighted. When a company enrols its staff in a savings scheme automatically, many may stay in it; "
        "when joining needs a form, some may never join. In each case the choice on offer is the same. What "
        "changes is which option happens if a person does nothing, and that turns out to matter a great deal.",
        "There are several reasons defaults are so powerful. Choosing takes effort, and many decisions do not seem worth the effort at the moment they are asked. People also read a default as a quiet recommendation: if the designers set it this way, perhaps this is what most people should do. And switching away from a default can feel like taking responsibility for whatever goes wrong next, while staying with it feels safe, even when it is not.",
        "This makes the person who sets a default far more influential than it might appear. A form designer, a "
        "software engineer or an official who writes a rule is often making a decision for thousands of people "
        "who will never notice that a decision was made. The default for privacy settings, for the size of a "
        "portion in a canteen or for whether a newsletter box is ticked can shape behaviour even when nobody "
        "discusses the setting.",
        "That influence can be used well. A canteen that serves a smaller portion of rice by default, while letting anyone ask for more, may reduce waste without forbidding anything. A savings scheme that enrols people automatically, while making it easy to leave, can help those who meant to save but never got round to it. In both cases nothing is taken away; only the starting point moves.",
        "Imagine two colleges offering a free weekly careers bulletin. At one, students who want it must sign "
        "up. At the other, everyone receives it unless they unsubscribe. A student who feels mildly interested "
        "might never take either step. Looking only at the mailing lists, a visitor could easily mistake a "
        "difference in form design for a difference in enthusiasm.",
        "It can also be abused. A subscription that renews silently, a box that adds insurance to a train ticket unless it is unticked, or a privacy setting that shares everything until someone finds the right menu all use the same force against the person rather than for them. The test is simple to state, if not always to apply: would most people, if they stopped to think, choose the default for themselves?",
        "For students who will design products, the lesson is that there is no neutral option. Leaving a box "
        "ticked or unticked is still a choice, and it will be made for every user who does not stop to look. "
        "The honest designer sets the default that serves the user, makes the alternatives easy to find, and "
        "accepts that many people may never change what they are given.",
    ), (
        Q("Which statement best sums up the passage?",
          ("People are too lazy to make their own decisions.",
           "The option that applies when a person does nothing strongly shapes behaviour, so whoever sets it carries a real responsibility.",
           "Defaults should be removed from all forms and apps.",
           "Savings schemes should always enrol people automatically."), 1,
          "What changes is which option happens if a person does nothing, and that turns out to matter a great deal.",
          "main_idea",
          "The passage explains why defaults are powerful, shows them used well and badly, and ends on the designer's duty. It never calls people lazy, and it says there is no neutral option, so defaults cannot simply be removed."),
        Q("According to the passage, why do people often treat a default as a recommendation?",
          ("They assume the designers set it because it suits most people.",
           "The law requires defaults to be the best choice.",
           "Defaults are usually explained in detail.",
           "Changing a default costs money."), 0,
          "if the designers set it this way, perhaps this is what most people should do", "detail",
          "The second paragraph gives this as one of the reasons defaults are powerful."),
        Q("Why might the college with the longer mailing list have no more enthusiastic readers than the other?",
          ("Every default is designed to cheat users.",
           "Students who take no action are counted as subscribers at only one college.",
           "Users always notice and change defaults.",
           "Designers are not allowed to leave boxes empty."), 1,
          "Leaving a box ticked or unticked is still a choice, and it will be made for every user who does not stop to look.",
          "inference",
          "An inactive student stays with the initial setting. Switching that setting can change enrolment even "
          "when interest stays constant."),
        Q("Which of these is a default used against the user, as the passage describes it?",
          ("A canteen serving a smaller portion but giving more on request.",
           "A checkout that silently adds a paid express upgrade unless the buyer unticks it.",
           "A savings scheme that is easy to leave.",
           "A form that asks the user to choose before continuing."), 1,
          "a box that adds insurance to a train ticket unless it is unticked", "application",
          "Like the insurance box, the upgrade makes an inattentive user pay extra. An explicit choice or an easy "
          "opt-out from a useful service serves a different purpose."),
        Q("What is the writer's attitude to defaults that steer people's choices?",
          ("Opposed to them in every case.",
           "Accepting, as long as the default serves the user and the alternatives are easy to reach.",
           "Indifferent, since people can always change them.",
           "Keen on using them to raise a company's sales."), 1,
          "The honest designer sets the default that serves the user, makes the alternatives easy to find", "attitude",
          "The writer approves of defaults that help (the canteen, the savings scheme) and condemns those that work against the person, so neither 'opposed in every case' nor 'indifferent' fits."),
    )),
    P("rd_ratings", "What a five-star rating hides", _t(
        "Before booking a hotel, ordering food or hiring a plumber, many of us now look at a number: the average rating out of five. It seems like the most efficient way to borrow the experience of thousands of strangers. Yet a little thought shows that the single number hides almost as much as it reveals, and that reading ratings well is a skill in its own right.",
        "Start with who writes reviews at all. Many customers never leave one. Those who do are often the ones "
        "who were delighted or furious, because a merely satisfactory meal may give a customer little reason to "
        "write. An average built from the two extremes can describe a place that hardly anyone actually "
        "experienced: a restaurant that is either wonderful or awful may show the same middling figure as one "
        "that is reliably ordinary.",
        "Even among those who do write, standards differ. One customer gives five stars to anything that arrives on time; another keeps five for a meal they will remember for years. The same experience can therefore earn very different numbers depending on who happens to describe it.",
        "Then there is the problem of what the stars are measuring. A three-star review may complain about the food, the delivery partner, the weather or the price of petrol. A hotel marked down because a guest's flight was cancelled has not become a worse hotel. The number adds together judgements about quite different things, some of which the business cannot control.",
        "Ratings can also drift upwards. On many platforms, anything below four stars is read as a warning, so "
        "reasonable customers give five to a service that was simply fine, and sellers learn to ask for five. "
        "Over time the scale loses most of its range. The difference between 4.6 and 4.8 may mean more than the "
        "difference between three and four once did, and newcomers to a platform rarely know this.",
        "Fake reviews add another layer. Some sellers pay for praise, some rivals post unfair complaints, and platforms spend a great deal of effort removing both. A burst of glowing reviews written in the same week, or several that repeat the same unusual phrases, is a reason to slow down rather than a reason to buy.",
        "None of this means ratings are useless. A large number of reviews smooths out a few odd ones, and a pattern repeated by many people is worth taking seriously. The skill lies in reading beyond the average: looking at how many people rated, reading the most recent complaints and the most recent praise, and noticing whether the problems mentioned are ones that would matter to you.",
        "The same habit is useful far outside shopping. Any single figure that summarises many judgements, from a college's placement percentage to a company's satisfaction survey, invites the same questions. Who was counted, what exactly were they asked, and what does the scale really mean in this particular place? A number is a starting point for thinking, not a replacement for it.",
    ), (
        Q("What is the writer's main point?",
          ("Online ratings are dishonest and should be ignored.",
           "An average rating hides a good deal, so it should be read with care rather than taken at face value.",
           "Businesses with fewer than four stars should be avoided.",
           "Only recent reviews are worth reading."), 1,
          "the single number hides almost as much as it reveals", "main_idea",
          "The passage lists what the number hides and then says ratings are not useless if read well, which rules out ignoring them."),
        Q("According to the passage, why do average ratings often rest on extreme experiences?",
          ("Platforms delete moderate reviews.", "Customers with ordinary experiences may have less reason to write.",
           "Most reviews are written by the sellers.", "Moderate reviews are counted twice."), 1,
          "a merely satisfactory meal may give a customer little reason to write", "detail",
          "The delighted and the furious have stronger reasons to respond, so moderate experiences may be "
          "underrepresented."),
        Q("Why might a newcomer dismiss a difference that an experienced user of a platform takes seriously?",
          ("It is too small to matter.",
           "The newcomer may not realise that a narrow gap near the top can signal a meaningful difference.",
           "It proves the higher-rated seller is dishonest.",
           "It means the same as the gap between three and four stars has always meant."), 1,
          "Over time the scale loses most of its range. The difference between 4.6 and 4.8 may mean more than the "
          "difference between three and four once did",
          "inference",
          "When ratings cluster near the top, a small gap may distinguish services that would once have been "
          "further apart."),
        Q("Why does the writer mention the hotel marked down because a guest's flight was cancelled?",
          ("To show that hotels are often blamed by angry guests.",
           "To show that a rating can mix in things the business does not control.",
           "To warn readers about airlines.",
           "To show that three-star reviews are usually false."), 1,
          "A hotel marked down because a guest's flight was cancelled has not become a worse hotel. The number "
          "adds together judgements about quite different things, some of which the business cannot control.", "purpose",
          "The example supports the paragraph's point that the stars add together judgements about different things, some outside the business's control."),
        Q("You need a quiet room for an exam trip. How should you assess a hotel's 4.5-star rating using the "
          "writer's advice?",
          ("Accept it, since 4.5 is a high average.",
           "Check the review count and read recent praise and complaints for comments about noise.",
           "Read only the five-star reviews.",
           "Ignore it and choose at random."), 1,
          "looking at how many people rated, reading the most recent complaints and the most recent praise, and "
          "noticing whether the problems mentioned are ones that would matter to you",
          "application", "The review count and recent comments help a buyer judge whether the average is representative and the complaints relevant."),
    )),
    P("rd_wider_road", "Why a wider road fills up again", _t(
        "When a city road is jammed every evening, the obvious answer is to make it wider. Add two lanes, the reasoning goes, and the same traffic will spread out and move faster. Many cities have done exactly this, often at great cost. Yet in a surprising number of cases, within a few years, the wider road is as crowded as the narrow one was. Transport planners have a name for what happens: induced demand.",
        "The idea is easier to grasp if we think about why the road was jammed in the first place. Not everyone who might use a road does so. Some people travel at other times to avoid the rush, some take the train, some work from home on certain days, and some simply do not make the trip. These choices are made partly because the road is slow. Take away the slowness, and many of those people change their minds.",
        "So a new lane brings a short period of relief, and then the drivers arrive. Some had been leaving at seven to avoid traffic and now leave at eight. Some had been taking the bus and now drive. New shops and housing appear along the faster road, and they bring their own trips. Each decision is sensible for the person making it, but together they fill the extra space.",
        "Planners sometimes describe this as a road finding its own balance. Congestion settles at the point where the delay is just bad enough to keep the remaining travellers away. Widen the road, and that point moves: more people travel before the delay again becomes bad enough to put the rest off. The jam returns, but now it holds more cars.",
        "This does not mean that roads should never be widened. A road that connects two places poorly, or that is dangerous, may well need more space. The point is narrower: widening a busy road in a growing city is unlikely, on its own, to end congestion for long, because it changes the behaviour that kept the congestion from being worse.",
        "The same reasoning runs in the other direction. When a road is narrowed or closed, the traffic does not always pile up on nearby streets as feared. Some trips move to other times, other routes or other modes, and some disappear. Planners call this traffic evaporation, and it has made some cities bolder about turning busy streets over to buses, cyclists and people on foot.",
        "For anyone who will plan systems, not only roads, the lesson is worth keeping. When something becomes cheaper or easier to use, people use more of it. A faster lift, a larger email inbox or a free cloud drive tends to fill up in the same way. Before adding capacity, it helps to ask what is holding demand back today, and what will happen when that limit is removed.",
    ), (
        Q("What is the passage mainly about?",
          ("Why cities should stop building roads.",
           "Why adding road space often fails to end congestion for long, because it changes how people choose to travel.",
           "How planners decide where new housing goes.",
           "Why buses are better than cars."), 1,
          "widening a busy road in a growing city is unlikely, on its own, to end congestion for long, because it "
          "changes the behaviour that kept the congestion from being worse", "main_idea",
          "People change routes, travel times or modes when driving becomes easier. Other reasons for widening a "
          "road remain valid."),
        Q("According to the passage, why did some people avoid the road before it was widened?",
          ("Tolls were too high.", "They travelled at other times or took the train because the road was slow.",
           "The road was closed at night.", "Their offices had moved away."), 1,
          "These choices are made partly because the road is slow.", "detail",
          "The second paragraph lists the choices and gives the slowness as the reason for them."),
        Q("What does the contrast between individual decisions and collective traffic imply?",
          ("The drivers deliberately create congestion.",
           "Reasonable choices can collectively recreate the problem that prompted the widening.",
           "The road can stay clear only if all travel times are fixed.",
           "The first improvement proves the planners solved congestion permanently."), 1,
          "Each decision is sensible for the person making it, but together they fill the extra space.", "inference",
          "The sentence sets the individual ('sensible') against the total ('together they fill the extra space')."),
        Q("In the discussion of narrowing a road, what does 'some disappear' refer to?",
          ("Some cars are taken off the roads by the police.",
           "Some trips are no longer made at all once the road is narrowed.",
           "Some nearby streets are closed.",
           "Some drivers move to other cities."), 1,
          "Some trips move to other times, other routes or other modes, and some disappear.", "vocabulary",
          "The subject of the sentence is trips: some move, and some are simply not made, which the next sentence calls traffic evaporation."),
        Q("A company's servers are often slow, and it plans to double their capacity. What would the writer advise it to consider first?",
          ("Nothing: more capacity always ends slowness.",
           "What is holding demand back now, since use may grow to fill the new capacity.",
           "Cutting access so that fewer people use the servers.",
           "Whether the existing traffic will be spread evenly across the new servers."), 1,
          "it helps to ask what is holding demand back today, and what will happen when that limit is removed",
          "application", "The last paragraph applies the road lesson to any system whose capacity is added."),
    )),
)
