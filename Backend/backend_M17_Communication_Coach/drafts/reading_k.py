"""Reading drafts, batch K (2026-12-21). Not live until approved."""
from __future__ import annotations

from ..round_bank import Passage as P
from ..round_bank import Question as Q


def _t(*paragraphs: str) -> str:
    return "\n\n".join(paragraphs)


ITEMS: tuple[P, ...] = (
    P("rd_sleep", "Sleep and learning", _t(
        "Students preparing for an important exam often treat sleep as the first thing to sacrifice. An extra three hours of study at night seems like a clear gain, while the cost, feeling a little tired the next day, seems small. Yet a good deal of research on memory suggests that this trade is often a poor one, because sleep is not simply time away from learning. It is part of how learning works.",
        "During the day, new information is held in a fragile form. Much of it is lost unless it is consolidated, a process in which memories are strengthened and linked to what is already known. Sleep appears to play a central role in this. People who sleep after learning tend to remember more the next day than those who stay awake for the same length of time.",
        "Sleep also seems to help with a different kind of learning: seeing patterns and connections. Problems that seemed stuck in the evening sometimes look clearer in the morning, as if the mind had continued to sort the material overnight. This is not magic, and it does not happen for every problem, but it is common enough that the old advice to 'sleep on it' has some basis.",
        "Lack of sleep, by contrast, affects attention, mood and judgement. A tired student reads the same paragraph three times without taking it in, makes careless errors in calculations and finds it harder to stay calm under pressure. An exam taken after a night of little sleep tests not only what the student knows but how well a tired brain can retrieve it, and the second can undo much of the first.",
        "This does not mean that every late night is a mistake. A student may have an unavoidable deadline, and "
        "a single difficult evening does not determine an entire term's results. The problem is a pattern of "
        "cutting sleep to make room for study, which tends to produce diminishing returns: each extra hour "
        "awake is less productive than the last, while the cost to the next day keeps rising.",
        "A more effective plan usually spreads study over many days, with regular sleep, rather than "
        "concentrating it in the final nights. Material reviewed several times, with sleep in between, may be "
        "easier to recall than material studied just once in a rush. The total hours may be similar, but their "
        "effect is very different, because each night of sleep helps to fix what was learned that day.",
        "The same applies to interview preparation. A candidate who practises for weeks and sleeps well before the interview is likely to think more clearly than one who stays up all night revising answers. The final night is better spent resting than learning something new, so that the mind can bring everything it already knows into the room the next morning.",
    ), (
        Q("What is the main idea of the passage?",
          ("Students should sleep more than ten hours a night.",
           "Sleep is part of how learning works, so cutting it to study more is often a poor trade.",
           "Exams should be held in the afternoon.",
           "Late nights always ruin exam results."), 1,
          "this trade is often a poor one, because sleep is not simply time away from learning. It is part of how "
          "learning works.", "main_idea",
          "The passage links sleep to retaining and retrieving material. It describes a trade-off without "
          "predicting the result of every exam."),
        Q("According to the passage, what happens to new information during the day?",
          ("It is stored permanently at once.", "It is held in a fragile form, and much is lost unless it is consolidated.",
           "It is all forgotten by evening.", "It becomes clearer over time without sleep."), 1,
          "new information is held in a fragile form. Much of it is lost unless it is consolidated", "detail", "It is stated in the second paragraph."),
        Q("Two students know the material equally well. Why might the one who stayed awake all night perform "
          "worse on the same paper?",
          ("The questions are harder in the morning.",
           "A tired brain retrieves knowledge less well, so the exam also tests tiredness.",
           "The student has forgotten everything.",
           "Examiners mark tired students more harshly."), 1,
          "tests not only what the student knows but how well a tired brain can retrieve it", "inference",
          "The fourth paragraph says the tiredness can undo much of what the student knows."),
        Q("In the fifth paragraph, what does 'diminishing returns' mean here?",
          ("Each extra hour of late study gives less benefit than the one before.",
           "Students do worse every year.", "Time spent revising earlier material increases each evening.",
           "Sleep becomes less useful over time."), 0,
          "each extra hour awake is less productive than the last", "vocabulary",
          "The phrase is explained after the colon in the same sentence."),
        Q("What does the passage suggest a candidate do on the night before an interview?",
          ("Stay up learning new topics.", "Rest, rather than try to learn something new.",
           "Memorise answers word for word.", "Sleep for only a few hours to stay alert."), 1,
          "The final night is better spent resting than learning something new", "application",
          "The last paragraph applies the passage to interview preparation."),
    )),
    P("rd_street_food", "The arithmetic of a street food stall", _t(
        "A stall selling pav bhaji or dosa on a busy street can look like the simplest business imaginable: a cart, a stove and a cook. Yet behind it lies a set of careful calculations about cost, time and location that would be familiar to any business student. Many stall owners have never studied economics formally, but they practise it every day, often with remarkable precision.",
        "Location is the first decision, and often the most important. A stall near a college gate, a bus stop "
        "or an office building at lunchtime may attract more lunchtime customers than the same stall a few "
        "streets away. Owners watch where people pass, at what hours and with how much time to spare. Some move "
        "their carts through the day, following the crowds from morning offices to evening markets. A good "
        "spot, once found, is guarded carefully.",
        "The menu is kept short for a reason. A few dishes, made again and again, mean fewer ingredients to "
        "buy, less waste and faster service. Speed matters because a stall's income depends on how many "
        "customers it can serve during the busiest hour. Imagine two neighbouring stalls. If a dish takes ten "
        "minutes at one and three at the other, a customer on a short break may choose the faster stall. Many "
        "owners prepare parts of each dish before the rush for exactly this reason.",
        "Prices are set with the neighbourhood in mind. A stall near a college charges what students can pay, and makes its profit from volume rather than margin. Many owners keep prices steady even when ingredient costs rise a little, adjusting portion sizes slightly instead, because regular customers notice a price increase far more than a slightly smaller serving. Changing the price is a decision taken carefully, and rarely.",
        "Trust is a large part of the business. Customers return to a stall that is clean, consistent and fair, and they tell others. An owner who remembers regulars and their preferences builds a loyalty that no advertising could buy. Many stalls survive for decades on reputation alone, passed down within families along with the recipes.",
        "The work is also hard and uncertain. Rain, festivals, road works or a new rule about where vendors may "
        "stand can wipe out a week's income. An owner with limited savings and no insurance may depend on "
        "today's sales to pay for tomorrow's ingredients. The skill with which they manage these risks, with "
        "little margin for error, is easy to underestimate.",
        "For students, a street food stall is a small, visible lesson in running a business. The same questions apply to a startup: where are the customers, what do they need, how quickly can it be delivered, what price will they accept, and how is trust built? The cart is small, but the thinking behind a successful one is not.",
    ), (
        Q("What is the passage mainly about?",
          ("Why street food is unhealthy.",
           "The careful business decisions behind a street food stall, and what they teach.",
           "How to cook pav bhaji.", "Why vendors should be moved off the streets."), 1,
          "behind it lies a set of careful calculations about cost, time and location", "main_idea",
          "Each paragraph takes one decision (location, menu, price, trust, risk) and the last draws the lesson."),
        Q("According to the passage, why do stalls keep their menus short?",
          ("Customers dislike choice.", "Fewer dishes mean fewer ingredients, less waste and faster service.",
           "The law limits the menu.", "Long menus cost more to print."), 1,
          "A few dishes, made again and again, mean fewer ingredients to buy, less waste and faster service.",
          "detail", "It is stated in the third paragraph."),
        Q("If costs rise briefly, which assumption might lead a vendor to protect the posted price rather than "
          "the portion size?",
          ("Smaller portions are healthier.",
           "Regular customers notice a price rise far more than a slightly smaller serving.",
           "Prices are fixed by the government.", "Customers prefer small portions."), 1,
          "regular customers notice a price increase far more than a slightly smaller serving", "inference",
          "The writer contrasts how readily regulars notice the two changes. A temporary change in portion size "
          "might attract less attention."),
        Q("How does the writer regard street food stall owners?",
          ("As untrained workers who make many mistakes.",
           "As skilled managers of cost, time and risk whose ability is easy to underestimate.",
           "As a problem for city traffic.", "As businesses that will soon disappear."), 1,
          "The skill with which they manage these risks, with little margin for error, is easy to underestimate.",
          "attitude", "The first paragraph says they practise economics 'with remarkable precision'."),
        Q("A student is planning a printing service near a college. Which question applies the passage's lesson "
          "about location and demand?",
          ("Which printer looks most impressive in a display?", "Where do students pass between classes, and which documents do they need quickly?",
           "Which colour should the shop sign be?", "How many machines would fill the available space?"), 1,
          "where are the customers, what do they need", "application",
          "The stall owner studies both foot traffic and what customers need during a short break. A printing "
          "service can ask the same questions."),
    )),
    P("rd_qr_payments", "The QR code on the vegetable cart", _t(
        "Imagine a vegetable seller who once had to carry a bag of coins to give customers change on every "
        "sale. Today, many carts carry a small printed square, a QR code, and customers can scan it with a "
        "payment app and confirm the amount. The change happened remarkably fast, and it shows how a technology "
        "spreads when it fits the needs of the people who use it rather than asking them to change.",
        "For the seller, the advantages are practical. There is no need to keep change ready, no risk of counterfeit notes and less cash to carry home at night. Payments arrive directly in a bank account, which over time creates a record of income. That record can matter: it may help a small trader show a lender that the business is steady enough to deserve a loan.",
        "For customers, the attraction is convenience. Small payments that once required finding exact change can be made in seconds, and a phone is something most people now carry everywhere. Because the same method works at a cart, a pharmacy and a large shop, people do not need to learn a different system for each place, and the habit spreads quickly once it starts. Each new seller who accepts it makes it more useful to every customer.",
        "Several conditions made this possible. Cheap smartphones and inexpensive mobile data put the necessary "
        "tools in millions of pockets. A common payment system let customers of different banks use the same "
        "printed code with compatible apps. And the cost to the seller was close to nothing: a printed code and "
        "a phone, with no special machine to buy.",
        "There are drawbacks. People without smartphones, or who are uncomfortable with them, can be left behind, and some older customers still prefer cash. Network problems can stop a payment at the worst moment. Fraud is a growing concern, as tricksters invent new ways to fool people into sending money, often by pretending that a payment request is a refund.",
        "There is also a question of privacy and records. A digital payment leaves a trace in a way that cash "
        "does not. For many people this is welcome, since it builds a history and can mean carrying less cash. "
        "For others it raises worries about how the records will be used. As with most technologies, the "
        "benefits and costs fall differently on different people.",
        "For students who will design products, the lesson is about fit. The QR code did not succeed because it was technically impressive; it is in fact a simple idea. It succeeded because it cost the seller almost nothing, worked with what customers already had and solved small, everyday problems. The most successful technologies often ask the least of the people who adopt them.",
    ), (
        Q("What is the main idea of the passage?",
          ("QR codes are the most advanced payment technology.",
           "QR payments spread quickly among small sellers because they fit existing needs at almost no cost, though they bring some drawbacks.",
           "Cash should be abolished.",
           "Vegetable sellers prefer cash."), 1,
          "it shows how a technology spreads when it fits the needs of the people who use it rather than asking them to change",
          "main_idea", "The code fits an existing routine without requiring a special machine. The writer also acknowledges access, network and privacy concerns."),
        Q("According to the passage, how can a record of digital payments help a small trader?",
          ("It reduces taxes.", "It may help show a lender that the business is steady enough for a loan.",
           "It brings more customers.", "It removes the need for a bank account."), 1,
          "it may help a small trader show a lender that the business is steady enough to deserve a loan", "detail",
          "It is stated in the second paragraph."),
        Q("What inconvenience could the common payment system spare a seller serving customers of several banks?",
          ("Checking whether each transaction went through.",
           "Displaying a separate code for every compatible app.",
           "Finding a working network connection.",
           "Checking the amount a customer paid."), 1,
          "A common payment system let customers of different banks use the same printed code with compatible apps.", "inference",
          "If several compatible apps can read one code, the seller need not display a different one for each app."),
        Q("How does the writer present the question of privacy around digital payments?",
          ("As a reason to ban digital payments.", "As a trade-off that affects different people differently.",
           "As a problem with no benefits on the other side.", "As unimportant."), 1,
          "the benefits and costs fall differently on different people", "attitude",
          "A payment history and less cash to carry may appeal to some people, while others worry about how the "
          "records will be used."),
        Q("According to the last paragraph, what should a product designer take from this example?",
          ("Make the technology as impressive as possible.",
           "Ask as little as possible of the people who adopt it: low cost, working with what they have, solving everyday problems.",
           "Design only for large shops.", "Avoid simple ideas."), 1,
          "The most successful technologies often ask the least of the people who adopt them.", "application",
          "The paragraph lists the three reasons the QR code succeeded."),
    )),
    P("rd_city_noise", "The cost of a noisy city", _t(
        "Horns, construction, generators, loudspeakers and traffic combine in many Indian cities into a noise "
        "that rarely stops. Some residents stop noticing it, the way one stops noticing a clock ticking. But "
        "not noticing a sound is not the same as being unaffected by it. Noise has costs that build up quietly, "
        "and they are easy to overlook precisely because people adapt to it.",
        "The most obvious cost is to sleep. Noise at night, even when it does not fully wake a person, can make sleep lighter and more broken. Over months, poorer sleep affects mood, concentration and health. Residents of busy roads often report feeling tired despite spending enough hours in bed, without connecting it to the traffic outside the window.",
        "Noise also affects concentration and learning. Students trying to study near a busy road or a construction site must work harder to keep their attention on a page. Schools located beside heavy traffic have to compete with it in every lesson. Even when nobody complains, the constant effort of filtering out sound is tiring, and some of the attention spent on it is lost to the work. A quiet room is, in this sense, a study aid.",
        "There are effects on health beyond sleep. For a resident trying to rest or concentrate, the strain of "
        "living with persistent noise can itself be a source of stress. Hearing itself can be damaged by "
        "repeated exposure to very loud sounds, such as loudspeakers at close range or heavy machinery, and "
        "some damage can be permanent.",
        "Part of the problem is that noise is a shared cost created by individual choices. A driver who sounds "
        "the horn gains a tiny advantage, perhaps a second or two, while everyone nearby bears a small cost. "
        "Each driver's contribution may seem trivial in isolation, even as repeated horn blasts disrupt an "
        "entire street. Economists call this kind of cost an externality: a cost borne by others that the "
        "person causing it does not pay.",
        "Solutions exist, and some cities have tried them. Rules on horn use, limits on loudspeakers at night, "
        "quieter road surfaces, barriers along highways and building layouts that shield quieter rooms can all "
        "help. Many of these measures are cheap compared with the costs of the noise itself, which are paid in "
        "sleep, health and lost attention. What they need is enforcement, and a shared understanding that quiet "
        "is not a luxury but a part of a healthy city.",
        "For engineers and planners, noise is a reminder that systems have side effects that are easy to ignore because no one measures them. A road designed only for speed and capacity may create a burden on everyone living beside it. Good design counts these hidden costs alongside the visible benefits, before the concrete is poured.",
    ), (
        Q("What is the main idea of the passage?",
          ("Indian cities are noisier than any others.",
           "City noise has hidden costs to sleep, attention and health, and reducing it needs shared rules and better design.",
           "Horns should be removed from all vehicles.",
           "People get used to noise, so it does no harm."), 1,
          "Noise has costs that build up quietly", "main_idea",
          "The first paragraph says not noticing a sound is not the same as being unaffected by it; the passage never compares cities."),
        Q("According to the passage, what can happen to sleep near a busy road?",
          ("It becomes deeper.",
           "It can become lighter and more broken, even when the person does not fully wake.",
           "It is not affected at all.", "It lasts longer."), 1,
          "Noise at night, even when it does not fully wake a person, can make sleep lighter and more broken.", "detail", "It is stated in the second paragraph."),
        Q("Why might a driver who dislikes a noisy street still see little reason to change their own use of the horn?",
          ("Horns are required by law.",
           "Each person's contribution seems trivial, though together they create a large shared cost.",
           "Drivers cannot hear their own horns.",
           "The noise is caused only by construction."), 1,
          "Each driver's contribution may seem trivial in isolation, even as repeated horn blasts disrupt an "
          "entire street.", "inference",
          "The driver gains a second or two while the cost is spread over everyone nearby."),
        Q("What does 'externality' refer to in the example of a driver sounding a horn?",
          ("A cost borne by others that the person causing it does not pay.",
           "A tax on loud vehicles.", "Noise that comes from outside the city.",
           "A benefit shared by everyone."), 0,
          "a cost borne by others that the person causing it does not pay", "vocabulary",
          "The paragraph defines the word after the colon."),
        Q("According to the last paragraph, what should planners do when designing a road?",
          ("Design only for speed and capacity.",
           "Count hidden costs such as noise alongside the visible benefits, before building.",
           "Never build roads near homes.",
           "Deal with noise after the road opens."), 1,
          "Good design counts these hidden costs alongside the visible benefits, before the concrete is poured.",
          "application", "The paragraph warns that a road designed only for speed and capacity can burden everyone beside it."),
    )),
)
