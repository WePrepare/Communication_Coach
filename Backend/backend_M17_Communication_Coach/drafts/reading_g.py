"""Reading drafts, batch G (2026-12-21). Not live until approved."""
from __future__ import annotations

from ..round_bank import Passage as P
from ..round_bank import Question as Q


def _t(*paragraphs: str) -> str:
    return "\n\n".join(paragraphs)


ITEMS: tuple[P, ...] = (
    P("rd_small_talk", "The use of small talk", _t(
        "Many students, especially those who think of themselves as practical, regard small talk as a waste of time. Why discuss the weather or the traffic when there is work to do? Yet in most workplaces, a few minutes of light conversation before a meeting, in a corridor or over tea does real work. It simply does work that is harder to see than a finished report.",
        "The first thing small talk does is signal friendliness at low cost. A question about someone's weekend asks for nothing important and risks nothing, but it shows interest in the person rather than only in what they can do. Over many such moments, people come to see each other as colleagues rather than as functions, and that changes how they behave when something goes wrong.",
        "It also builds a channel before it is needed. When a problem arises, people turn first to those they "
        "already know. Someone who has chatted with a person in the accounts team over tea can send a quick "
        "message to sort out a delay; a newcomer without that contact may have to send a formal request and "
        "wait. The informal network, built from small conversations, is often how work actually gets done.",
        "Small talk carries information too. A remark that a client seemed unhappy, that a project is behind "
        "schedule or that someone is thinking of leaving often travels first through casual conversation. A "
        "colleague who relies entirely on scheduled briefings may not hear that news until the next meeting, "
        "even when other members of the team are already acting on it.",
        "For people who find it difficult, it helps to know that small talk follows a simple pattern. It begins with something shared and safe: the place, the event, the weather, the food. It moves through a question that invites more than a one-word answer, such as 'How did you end up working on this?' And it ends gracefully, with a reason to leave that does not suggest boredom. None of this requires brilliance, only attention.",
        "Listening matters more than speaking. The best small talk often consists of asking a good follow-up question and showing interest in the answer. People tend to remember a conversation as pleasant when they did much of the talking and felt listened to. A short question that picks up something the other person said, such as 'You mentioned you moved from Kochi; how are you finding the city?', does more than a clever remark.",
        "Interviews often begin with a minute or two of this kind of talk, and candidates sometimes treat it as noise before the real questions. It is not. The interviewer is forming a first impression of what the candidate would be like to work with every day. A relaxed, friendly, brief exchange at the start is not a distraction from the interview. In a sense, it is the first answer.",
    ), (
        Q("What is the writer's main argument?",
          ("Small talk is a waste of time at work.",
           "Light conversation does real, if hidden, work: it builds trust, useful connections and a flow of information.",
           "Interviews should start without small talk.",
           "Quiet people should avoid office conversations."), 1,
          "The informal network, built from small conversations, is often how work actually gets done.", "main_idea",
          "Each later paragraph names one kind of hidden work: friendliness, a channel for problems, and information."),
        Q("According to the passage, when do people tend to remember a conversation as pleasant?",
          ("When the other person told a good joke.", "When they did much of the talking and felt listened to.",
           "When it was very short.", "When it was about work."), 1,
          "People tend to remember a conversation as pleasant when they did much of the talking and felt listened to.",
          "detail", "It is stated in the sixth paragraph."),
        Q("Why might two equally attentive colleagues who attend all the same meetings hear about a delay at "
          "different times?",
          ("They are not invited to meetings.",
           "News such as an unhappy client or a delayed project often travels first through casual conversation.",
           "They do not read their email.", "Their manager keeps things from them."), 1,
          "often travels first through casual conversation", "inference",
          "If news travels first through conversations they avoid, they hear it only later, through other routes."),
        Q("In the third paragraph, what does it mean that small talk 'builds a channel before it is needed'?",
          ("It sets up a formal reporting system.",
           "It creates a relationship that can be used quickly when a problem later arises.",
           "It means installing a new messaging app.",
           "It means scheduling regular meetings."), 1,
          "When a problem arises, people turn first to those they already know.", "vocabulary",
          "The paragraph's example shows the 'channel': a quick message to someone already known, instead of a formal email and a wait."),
        Q("An interviewer opens with a friendly question about the journey. How should the candidate respond?",
          ("As noise to get through quickly.",
           "Answer briefly and warmly, treating the exchange as part of the interview.",
           "As a chance to list their achievements.",
           "As a time to ask about salary."), 1,
          "The interviewer is forming a first impression of what the candidate would be like to work with every day.",
          "application", "The paragraph ends: 'In a sense, it is the first answer.'"),
    )),
    P("rd_lifts", "How the lift shaped the city", _t(
        "Before the safety lift, the height of a building was limited less by engineering than by legs. Few "
        "people wanted to climb more than five or six flights of stairs every day, so most buildings stopped "
        "around there. The upper floors of a tall building were often the least desirable, rented cheaply to "
        "those who could not afford the lower ones. The invention of a lift with a brake designed to catch it "
        "if its cable broke changed all of this.",
        "Once a safe lift existed, height stopped being a burden and became an attraction. The top floors, with "
        "their light, views and quiet, could command higher rents than floors below. Buildings grew taller as "
        "fast as engineers could find ways to support them, and the familiar skylines of the world's great "
        "cities began to take shape. A small device for moving people up and down had reorganised the value of "
        "space.",
        "The lift also changed how cities spread. A city that can build upwards can fit far more people and offices onto the same land, close to transport and to each other. Without lifts, the same population would need to spread outwards, with longer journeys and more land covered by buildings. Much of what makes dense cities efficient, from short commutes to busy shops, depends on this quiet machine.",
        "There are costs as well. Tall buildings need lifts that work reliably, and a building whose lifts fail can trap elderly or disabled residents on upper floors. They need pumps to push water to the top, and plans for escaping a fire when the lifts cannot be used. In cities where maintenance is poor, the convenience of height can turn into a daily struggle.",
        "The story of the lift is a good example of how a modest invention can have effects far larger than its "
        "creators imagined. A designer working on a safety brake for a lifting platform might not anticipate "
        "changes in the shape of cities, the price of land or the way people live. The effects came from "
        "countless decisions by builders, buyers and planners, each responding to what had become possible.",
        "Similar stories can be told about other technologies. The shipping container, a simple standard box, changed world trade by making it cheap to move goods between ships, trains and lorries. Mobile phones changed how small businesses find customers. In each case, the device itself was not the whole story. What mattered was how people reorganised their lives and work around it.",
        "For engineers, this suggests a useful habit: asking not only whether a new design works, but what people will do differently once it exists. The second question is harder to answer and easy to ignore, yet it often decides whether an invention remains a curiosity or reshapes the world around it.",
    ), (
        Q("What is the passage mainly about?",
          ("How to build a safe lift.",
           "How a modest invention, the safe lift, reshaped cities through the many choices people made around it.",
           "Why tall buildings are dangerous.",
           "The history of the shipping container."), 1,
          "A small device for moving people up and down had reorganised the value of space.", "main_idea",
          "The dangers of height and the shipping container are parts of the argument, not its subject."),
        Q("Which floors does the writer say were often least desirable before safe lifts?",
          ("The ground floor", "The upper floors", "The middle floors", "The basement"), 1,
          "The upper floors of a tall building were often the least desirable", "detail",
          "It is stated in the first paragraph; the second says the safe lift reversed it."),
        Q("Why might a city forced to limit building heights find it harder to keep commutes short as its "
          "population grows?",
          ("Its roads would be narrower.",
           "If offices and homes spread outwards, more people may live far from work.",
           "It would have fewer trains.", "People would walk more slowly."), 1,
          "the same population would need to spread outwards", "inference",
          "Building upwards keeps people close to transport and to each other; spreading outwards puts more distance between them."),
        Q("Why does the writer mention the shipping container?",
          ("To show that containers matter more than lifts.",
           "As another simple invention whose largest effects came from how people reorganised around it.",
           "To explain how lifts are transported.",
           "To argue that trade should be reduced."), 1,
          "What mattered was how people reorganised their lives and work around it.", "purpose",
          "The sixth paragraph opens 'Similar stories can be told about other technologies'."),
        Q("According to the last paragraph, what extra question should an engineer ask about a new design?",
          ("How cheaply can it be made?", "What will people do differently once it exists?",
           "Who invented something similar?", "How tall can it be?"), 1,
          "what people will do differently once it exists", "detail",
          "The last paragraph calls this the harder, easily ignored question."),
    )),
    P("rd_sorting_waste", "Sorting waste at the source", _t(
        "Every household produces a mix of waste: food scraps, paper, plastic, glass, batteries and things that "
        "fit no category at all. When all of it goes into a single bag, it becomes very hard to do anything "
        "with except bury or burn it. When it is separated at home, with food scraps kept apart from dry "
        "recyclables and used batteries set aside for separate collection, much of it can be composted, "
        "recycled or sold. The difference is made in the kitchen, not at the dump.",
        "The reason is simple. Food scraps mixed with paper make the paper too dirty to recycle, and plastic mixed with food is expensive to clean. Once materials are mixed, separating them again takes labour, water and machinery, and often costs more than the materials are worth. Separating them at the source, when each item is in someone's hand, costs only a few seconds.",
        "Wet waste, the food and garden scraps, makes up a large share of what many Indian households throw away. Composted, it becomes a useful fertiliser. Dumped with everything else in a landfill, it rots without air and produces methane, a gas that warms the planet far more strongly than carbon dioxide does, along with liquid that can seep into groundwater. The same scraps are a resource in one place and a problem in another.",
        "Dry waste has its own economy. Paper, cardboard, metal and many plastics have buyers, and in many cities an informal network of waste pickers and small dealers collects, sorts and sells them. These workers recover a great deal of material, often in difficult and unsafe conditions and for little pay. Clean, separated dry waste makes their work faster, safer and more valuable.",
        "Why, then, do so many households still use one bin? Habit is part of it, and so is doubt: people "
        "suspect that the collection truck mixes everything together anyway, so their effort is wasted. "
        "Sometimes the suspicion is justified. Separation at home only works if collection, transport and "
        "processing keep the streams apart, and a household that sees collectors empty both bags into the same "
        "compartment may stop sorting.",
        "This makes waste a good example of a system problem. No single household, collector or official can solve it alone, and each can blame the others for failing. Improvements usually come when several parts change together: households sort, collectors keep the streams separate, local composting takes the wet waste, and dealers are paid fairly for the dry. Each part makes the others worthwhile.",
        "For students who will work on systems of any kind, the lesson is to look at the whole chain. A brilliant solution at one stage achieves little if the next stage undoes it. And the cheapest place to solve a problem is often the earliest one, where a little care costs seconds instead of the hours needed to fix the mess later.",
    ), (
        Q("What is the main point of the passage?",
          ("Landfills should be banned.",
           "Separating waste at home is cheap and makes reuse possible, but it works only if the rest of the chain keeps the streams apart.",
           "Waste pickers should be replaced by machines.",
           "Plastic should never be used."), 1,
          "Separation at home only works if collection, transport and processing keep the streams apart", "main_idea",
          "The first paragraphs argue for sorting at home; the fifth and sixth add that it depends on collection and processing."),
        Q("According to the passage, what happens to wet waste dumped in a landfill?",
          ("It turns into fertiliser.",
           "It rots without air and produces methane, and liquid that can seep into groundwater.",
           "It dries out and disappears.", "It is collected by dealers."), 1,
          "it rots without air and produces methane, a gas that warms the planet far more strongly than carbon "
          "dioxide does, along with liquid that can seep into groundwater.", "detail", "It is stated in the third paragraph."),
        Q("Why might showing residents that a collection truck has separate compartments encourage them to "
          "continue sorting?",
          ("It makes the sorting itself take less time.",
           "It reassures them that their work will not be undone during collection.",
           "It guarantees a fixed price for all dry waste.", "It makes sorting at home unnecessary."), 1,
          "people suspect that the collection truck mixes everything together anyway, so their effort is wasted",
          "inference", "If residents doubt whether separate bags stay separate, seeing how collection works can address that doubt."),
        Q("What does the writer mean by calling waste 'a system problem'?",
          ("It is a problem caused by computer systems.",
           "No single part can solve it alone, because each part depends on the others.",
           "It is a problem only for the government.",
           "It is too complex to be solved at all."), 1,
          "No single household, collector or official can solve it alone", "vocabulary",
          "The sixth paragraph explains the phrase in the sentence that follows it, and ends 'Each part makes the others worthwhile'."),
        Q("Several offices submit forms to a central team that spends hours repairing missing entries. Where "
          "would the writer look for a low-cost fix first?",
          ("At the final stage, where all the parts come together.",
           "At the entry stage, with a quick check before each form is submitted.",
           "Wherever the most money is available.",
           "At the stage with the most workers."), 1,
          "the cheapest place to solve a problem is often the earliest one", "application",
          "A check as each form is filled in resembles separating materials at the source. It can save a much "
          "larger repair job downstream."),
    )),
    P("rd_libraries", "What a library is for now", _t(
        "When almost any fact can be found on a phone in seconds, it is reasonable to ask what libraries are for. If their purpose was only to store information and lend it out, the internet would have made them obsolete. Yet in many towns and colleges, libraries remain crowded, especially around exam time. The crowds suggest that libraries were never only about information.",
        "One thing a library offers is space: often quiet and available without a charge to readers. For a "
        "student who shares a small home with a large family, or lives in a noisy hostel, a desk in a library "
        "may be the only place to study for long hours without interruption. The value of this is hard to see "
        "from a comfortable room, but it is very real for those who have no alternative.",
        "Libraries also offer a kind of attention that is increasingly rare. A phone can place a textbook "
        "beside a stream of messages, videos and notifications. A library reading room can give a reader a "
        "break from these interruptions because its rules, its silence and the example of other people working "
        "all push the reader towards sustained concentration. People sometimes go to a library not to find "
        "information but to escape it.",
        "Then there is the matter of finding the right thing rather than just anything. A search engine may be "
        "more helpful with a precise question than with deciding what to ask in the first place. A "
        "well-organised library, and a good librarian, can lead a student from a vague interest to the books "
        "that define a field, including some they would never have thought to search for. Browsing a shelf is a "
        "way of discovering questions as well as answers.",
        "Access is another reason. Many important books and journals are expensive, and a single subscription can cost more than a student spends on food in a month. Libraries pool resources so that one copy serves many readers. For students without money to spare, this is not a convenience but the difference between reading a book and never seeing it.",
        "None of this means libraries can stay as they were. Many have added computers, internet access, digital loans and spaces for group work, and some host workshops, exhibitions and talks. The most successful seem to understand that their purpose is not to defend the printed book but to give people what they need in order to learn, whatever form that takes.",
        "For students, the practical point is that a library is a tool worth using deliberately. Going there to "
        "study is a choice to remove distractions. Asking a librarian for help is a way to search better. And "
        "reading something found by browsing, rather than by searching, is a way to meet ideas a search might "
        "have missed.",
    ), (
        Q("What is the main idea of the passage?",
          ("Libraries are obsolete because of the internet.",
           "Libraries still matter because they offer space, focus, guidance and access, not only information.",
           "Every student should buy their own books.",
           "Libraries should stop lending printed books."), 1,
          "The crowds suggest that libraries were never only about information.", "main_idea",
          "Each later paragraph names something a library offers beyond information: space, attention, guidance, access."),
        Q("Which task does the writer suggest a search engine may be less helpful with?",
          ("Answering precise questions.", "Suggesting what to ask.", "Finding books.", "Returning results quickly."), 1,
          "A search engine may be more helpful with a precise question than with deciding what to ask in the first place.", "detail",
          "It is stated in the fourth paragraph."),
        Q("Why might people go to a library 'not to find information but to escape it'?",
          ("Libraries have no books worth reading.",
           "Its reading room can help them focus away from digital distractions.",
           "They are hiding from their families.",
           "The internet is too slow at home."), 1,
          "its rules, its silence and the example of other people working all push the reader towards sustained concentration",
          "inference",
          "Escaping information here means reducing competing demands on attention so the reader can concentrate "
          "on one source."),
        Q("What is the writer's attitude to libraries that add computers, digital loans and group spaces?",
          ("Disapproving, since libraries should stay as they were.",
           "Approving, since a library's purpose is to help people learn in whatever form that takes.",
           "Indifferent.", "Worried that books will disappear."), 1,
          "their purpose is not to defend the printed book but to give people what they need in order to learn",
          "attitude", "The sixth paragraph begins 'None of this means libraries can stay as they were'."),
        Q("Why does the writer mention a student who shares a small home with a large family?",
          ("To criticise large families.",
           "To show that a quiet, free place to study can be essential for students who have no alternative.",
           "To argue that hostels are better than homes.",
           "To explain why libraries are crowded only at exam time."), 1,
          "a desk in a library may be the only place to study for long hours without interruption", "purpose",
          "The example illustrates the first thing a library offers: space, which matters most to those without it."),
    )),
)
