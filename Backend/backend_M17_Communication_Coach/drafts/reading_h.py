"""Reading drafts, batch H (2026-12-21). Not live until approved."""
from __future__ import annotations

from ..round_bank import Passage as P
from ..round_bank import Question as Q


def _t(*paragraphs: str) -> str:
    return "\n\n".join(paragraphs)


ITEMS: tuple[P, ...] = (
    P("rd_good_enough", "When good enough is best", _t(
        "Choosing a phone, a laptop or even a place to eat can take hours if we insist on finding the best option. There are dozens of models, hundreds of reviews and endless comparisons. Some people enjoy this, but many find that the search leaves them tired and, oddly, less satisfied with what they finally choose. The problem may lie not in the options but in the goal of finding the very best.",
        "Psychologists distinguish between two styles of choosing. Maximisers try to find the best possible option and keep searching in case something better exists. Satisficers set a standard of what would be good enough and take the first option that meets it. The word combines 'satisfy' and 'suffice', and it describes a strategy rather than laziness: a satisficer can have very high standards, as long as they are fixed in advance.",
        "Consider what can happen when two graduates compare job offers. A maximiser may secure a higher "
        "starting salary than a classmate who stopped searching earlier. Yet maximisers can feel less happy "
        "with their choices, more troubled by regret and more likely to wonder about the options they did not "
        "take. The extra searching can buy a better result and a worse feeling about it.",
        "Part of the reason is that every choice now has a long shadow of alternatives. When there were three phones to choose from, comparing them was easy and finished quickly. With a hundred, there is always another one that might have been better, and the effort spent searching makes the chooser feel that the result ought to be perfect. Anything less feels like a failure, even when it is perfectly fine.",
        "This does not mean that every decision should be made quickly. A choice of career, a large financial commitment or a decision about health may deserve long and careful thought. The skill lies in matching effort to importance: spending time on choices that matter and that can be improved by research, and making the rest quickly, by a sensible standard, without looking back.",
        "The idea also applies to work. A report can be polished forever, and code can always be made a little cleaner. At some point the improvements stop being worth their cost, and the work should be finished and shared. Knowing when something is good enough to send is not a lowering of standards. It is a judgement about where the next hour of effort will do the most good.",
        "For students facing placement season, the idea is worth considering. Searching endlessly for the perfect company can mean missing good offers while comparing them. Deciding in advance what matters most, such as the kind of work, the people and the chance to learn, and accepting an offer that meets those standards, often leads to a better start and a calmer mind than holding out for an ideal that may not exist.",
    ), (
        Q("What is the main idea of the passage?",
          ("People should always choose the cheapest option.",
           "Searching for the best can bring regret, so the effort spent choosing should match the importance of "
           "the decision.",
           "Satisficers have low standards.",
           "Students should accept the first job offer they receive."), 1,
          "The skill lies in matching effort to importance", "main_idea",
          "The second paragraph says satisficers can have very high standards, and the last advises accepting an offer that meets your standards, not simply the first."),
        Q("What combination of outcomes does the example of the graduates illustrate?",
          ("Better results, but less satisfaction with them.", "Worse results, but more satisfaction.",
           "Faster decisions.", "Fewer regrets."), 0,
          "The extra searching can buy a better result and a worse feeling about it.", "detail",
          "A higher salary can coexist with lingering doubt about offers that were passed up."),
        Q("Why might a chooser who read far more reviews feel particularly disappointed by a minor flaw?",
          ("Shops promise perfect products.",
           "The long search makes them feel the effort should be repaid with a perfect choice, and another option always seems possible.",
           "Friends criticise their choices.",
           "More choices always mean better products."), 1,
          "the effort spent searching makes the chooser feel that the result ought to be perfect", "inference",
          "The fourth paragraph links the effort of searching to the expectation of perfection, and the hundred options to the sense that another might have been better."),
        Q("In the second paragraph, what does 'satisficer' describe?",
          ("Someone who is never satisfied.",
           "Someone who sets a standard in advance and takes the first option that meets it.",
           "Someone who always chooses the cheapest option.",
           "Someone who lets others decide."), 1,
          "Satisficers set a standard of what would be good enough and take the first option that meets it.",
          "vocabulary", "The paragraph defines the word, and adds that the standard can be high."),
        Q("A student has two good job offers but keeps waiting for a better one. What would the writer suggest?",
          ("Keep waiting until the perfect company appears.",
           "Decide what matters most, and accept an offer that meets those standards.",
           "Accept whichever offer pays the most.",
           "Ask friends to choose."), 1,
          "accepting an offer that meets those standards", "application",
          "The last paragraph applies the idea to placement season."),
    )),
    P("rd_repair", "The repair shop on the corner", _t(
        "In many Indian towns there is a small shop, sometimes no more than a counter under a staircase, where "
        "phones, mixers, fans and televisions are brought back to life. The person behind the counter may have "
        "no formal training in electronics. Yet with a soldering iron, a few spare parts and a great deal of "
        "patience, they fix devices that the manufacturer's service centre has declared beyond repair.",
        "These shops survive because repair is often far cheaper than replacement. A cracked screen, a worn charging port or a burnt capacitor can make a device useless, though the rest of it works perfectly. Replacing one small part costs a fraction of a new device, and for many households that difference matters a great deal. The repair shop turns a large expense into a small one.",
        "Repair also keeps a surprising amount of waste out of landfills. Electronic waste contains metals that "
        "are valuable and others that are toxic, and much of it is handled unsafely when thrown away. If a "
        "repair lets someone use the same phone for three more years, it can delay the need for a replacement. "
        "Making a new phone requires raw materials, energy and transport, even if the old one still works apart "
        "from a single faulty part.",
        "Manufacturers have not always made this easy. Some devices are glued shut, use unusual screws or tie parts together with software so that a replacement from another source will not work. Official repair can be expensive, and spare parts and repair manuals are sometimes unavailable to independent shops. Campaigners in several countries have argued for a 'right to repair', asking that manufacturers make parts, tools and information available to everyone.",
        "Manufacturers point to real concerns of their own. A poorly done repair can make a device unsafe, especially where batteries are involved, and a sealed design can be thinner, lighter and more resistant to water. Some argue that customers prefer these qualities over repairability. The debate is about how to weigh these benefits against the costs of devices that are hard to fix.",
        "Whatever the outcome, the repair shop teaches a valuable way of thinking. Its owners learn by taking things apart, forming a guess about what is wrong, testing it and trying again. They work without complete information and with limited parts, improvising solutions that are good enough to last. This is the same loop that engineers use when debugging software or diagnosing a failing machine.",
        "Students of engineering could do worse than spend an afternoon watching such work. The fault-finding is methodical, the improvisation is clever, and the knowledge, most of it learned by doing, is impressive. It is also a reminder that the most useful engineering is often not the invention of something new, but keeping what already exists working a little longer.",
    ), (
        Q("What is the passage mainly about?",
          ("Why manufacturers glue phones shut.",
           "Why small repair shops matter, the debate about repairability, and the way of thinking repair teaches.",
           "How to open a repair shop.",
           "Why new phones are better than old ones."), 1,
          "the most useful engineering is often not the invention of something new, but keeping what already exists working a little longer",
          "main_idea",
          "The passage covers the shop's value (cost and waste), the debate (fourth and fifth paragraphs) and the lesson for engineers; glued phones are one detail."),
        Q("According to the passage, why can a device become useless even though most of it works?",
          ("Its software is out of date.", "One small part, such as a charging port, has failed.",
           "The manufacturer stops supporting it.", "It has been dropped in water."), 1,
          "A cracked screen, a worn charging port or a burnt capacitor can make a device useless", "detail",
          "It is stated in the second paragraph."),
        Q("How could repairing one faulty part reduce demand for materials even if the owner eventually buys "
          "another phone?",
          ("The repaired phone would need no further maintenance.",
           "Using it longer can reduce how often a replacement must be made.",
           "All its parts can then be reused indefinitely.",
           "Repair eliminates the cost of transporting spare parts."), 1,
          "If a repair lets someone use the same phone for three more years, it can delay the need for a replacement.", "inference",
          "Each extra year of use postpones buying a replacement, and with it the costs of making one."),
        Q("How does the writer present the manufacturers' side of the repair debate?",
          ("As dishonest excuses.",
           "As real concerns, such as safety and water resistance, to be weighed against the costs of hard-to-fix devices.",
           "As the only correct view.", "As irrelevant to customers."), 1,
          "Manufacturers point to real concerns of their own.", "attitude",
          "The fifth paragraph presents their concerns fairly and calls the debate a matter of weighing benefits against costs."),
        Q("Why does the writer compare the shop owner's work to debugging software?",
          ("To show that shop owners could become programmers.",
           "To show that both follow the same loop of guessing what is wrong, testing and trying again.",
           "To argue that software is easier to fix than hardware.",
           "To criticise engineers."), 1,
          "This is the same loop that engineers use when debugging software", "purpose",
          "The sixth paragraph describes the owner's loop and then names it as the engineer's loop too."),
    )),
    P("rd_meetings", "Why meetings run long", _t(
        "A meeting scheduled for an hour can easily take an hour, even when the decision it was called to make "
        "could have been reached in fifteen minutes. A meeting scheduled for thirty minutes on the same topic "
        "often finishes in thirty. A useful way to describe the pattern is that the amount of time we reserve "
        "for a task can influence how much time we take to do it.",
        "Part of the reason is that the time limit acts as a target rather than a ceiling. If an hour has been set aside, there seems no hurry to decide, so discussion wanders, points are repeated and side topics are raised. Nobody wants to be the person who ends a meeting early when everyone has blocked the time, and so the conversation expands to the edge of the slot.",
        "A second reason is that many meetings lack a clear purpose. A meeting called 'to discuss the project' has no natural end, because discussion can always continue. A meeting called 'to decide which of the two designs to build' ends when the decision is made. When the purpose is vague, the time limit becomes the only signal that the meeting is over.",
        "Large meetings make this worse. Each extra person brings their own questions and points, and each wants a chance to speak. People who are present only to listen still feel they should contribute something. In a meeting of twelve, a single round of everyone saying a few words can take twenty minutes, and nothing has been decided.",
        "Teams that run short meetings tend to follow a few habits. They state the purpose in the invitation, ideally as a decision to be made. They invite only the people needed for that decision. They send the background material beforehand so the meeting is not spent reading it aloud. And they schedule less time than seems necessary, because a short limit keeps the discussion focused.",
        "Some decisions do not need a meeting at all. A question that one person can answer, an update that can be read in two minutes, or a choice between clear options can often be handled by a short written message. Meetings are most useful when people genuinely need to think together, and least useful when they are used only to share information that could have been sent.",
        "The same principle applies to individual work. A task given a whole day tends to take the whole day; the same task given two focused hours often fits in two. Setting a deadline shorter than feels comfortable is not a way of rushing. It is a way of discovering how long the task really needed, once the extra time is no longer there to fill.",
    ), (
        Q("What is the main point of the passage?",
          ("Meetings should be banned at work.",
           "Work, including meetings, tends to fill the time given to it, so purpose, size and time limits should be set with care.",
           "Large teams are always inefficient.",
           "Written updates should replace every decision meeting."), 1,
          "the amount of time we reserve for a task can influence how much time we take to do it", "main_idea",
          "The sixth paragraph says meetings are useful when people need to think together, so banning them goes too far."),
        Q("According to the passage, when does a meeting called 'to decide which of the two designs to build' end?",
          ("When the hour is over.", "When the decision is made.", "When everyone has spoken.",
           "When the manager leaves."), 1,
          "ends when the decision is made", "detail", "It is stated in the third paragraph."),
        Q("Why might a manager underestimate the cost of inviting six observers to a short decision meeting?",
          ("They ask to leave early.",
           "They feel they should contribute something, so they add points of their own.",
           "They arrive late.", "They take notes slowly."), 1,
          "People who are present only to listen still feel they should contribute something.", "inference",
          "Each contribution adds time, and the fourth paragraph shows how a round of a few words each can fill twenty minutes."),
        Q("What does it mean that the time limit 'acts as a target rather than a ceiling'?",
          ("The meeting aims to use all the time set aside, instead of treating it as the most it may take.",
           "The meeting must end before the time limit.",
           "The meeting must reach its decision before a deadline is announced.",
           "The team treats the allotted time as a minimum that must be exceeded."), 0,
          "If an hour has been set aside, there seems no hurry to decide", "vocabulary",
          "A ceiling is a maximum; a target is something to reach. The paragraph describes discussion expanding to the edge of the slot."),
        Q("A manager wants to share a two-minute update with the team. What does the passage suggest?",
          ("Call a one-hour meeting so that everyone can discuss it.",
           "Send it as a short written message instead of holding a meeting.",
           "Invite everyone in the company.",
           "Schedule the meeting at the end of the day."), 1,
          "an update that can be read in two minutes", "application",
          "The sixth paragraph lists such an update among things a short written message can handle."),
    )),
    P("rd_cooling", "Keeping cool before air conditioning", _t(
        "Long before electric fans and air conditioners, people in hot parts of India built houses that stayed bearable through long summers. Walking into an old courtyard house or a stone mansion in Rajasthan on a hot afternoon can still be a surprise: the air inside is noticeably cooler than the street outside, without a machine in sight. The cooling comes from the design itself.",
        "Thick walls are one part of the answer. Thick stone or earthen walls can store heat and delay its "
        "passage into a room. Where days are hot and nights are cool, the warmth may reach the inner rooms only "
        "in the evening, when ventilation can carry it away. The timing matters as much as the thickness of the "
        "wall. A room used mainly in the afternoon may benefit even if the same wall releases warmth after the "
        "occupants leave for the day.",
        "Courtyards help in another way. Warm air rises out of an open courtyard, drawing cooler air in through rooms and corridors to replace it. In the morning the courtyard, shaded by the surrounding walls, holds a pocket of cool air from the night. Plants, and a small pool of water where there is one, cool the air further as water evaporates.",
        "Even the windows were designed for heat. Small openings high in the walls let hot air escape, while carved stone screens called jaalis broke the sunlight into small patches and let breezes pass through. Deep verandas and overhanging roofs kept direct sun off the walls during the hottest hours. Each feature did a small part of the work, and together they did a great deal.",
        "Many modern buildings ignore these lessons. Large unshaded glass fronts may admit enough heat to make "
        "a room uncomfortable, especially if the building has no way of letting hot air escape. The result is "
        "high electricity bills, and the heat pumped out of air-conditioned buildings warms the streets around "
        "them, making the city hotter for everyone outside.",
        "Architects have begun to return to some older ideas, combined with new materials. Shaded windows, light-coloured roofs that reflect sunlight, walls that store and release heat slowly, and layouts that let air flow through rooms all reduce the need for machines. None of these ideas is new. What is new is the willingness to treat them as engineering rather than as old-fashioned decoration.",
        "The broader lesson is that a problem can sometimes be designed away instead of solved by adding power. Before reaching for a larger machine, it is worth asking whether the shape of the thing itself could do some of the work. A house that stays cool by its design costs less to run, keeps working when the electricity fails, and was, in a sense, the original smart building.",
    ), (
        Q("What is the passage mainly about?",
          ("Why air conditioners should be banned.",
           "How traditional building design kept houses cool without machines, and why that thinking still matters.",
           "The history of Rajasthan.",
           "Why glass buildings are beautiful."), 1,
          "The cooling comes from the design itself.", "main_idea",
          "The passage explains walls, courtyards and windows, then what modern buildings lose and the wider lesson; Rajasthan is the setting of one example."),
        Q("According to the passage, how do thick walls help keep a house cool?",
          ("They reflect all sunlight.",
           "They can store heat and delay the warming of the rooms inside.",
           "They contain water pipes.", "They block all breezes."), 1,
          "Thick stone or earthen walls can store heat and delay its passage into a room.", "detail", "A delay in heat reaching the interior can allow cooler evening air to remove it."),
        Q("Why would a house cooled by its design 'keep working when the electricity fails'?",
          ("It has a backup generator.",
           "Its cooling comes from walls, courtyards and shade, not from machines that need power.",
           "It is connected to solar panels.", "It is used only in winter."), 1,
          "the air inside is noticeably cooler than the street outside, without a machine in sight", "inference",
          "Every cooling feature the passage describes works without electricity, so a power cut does not stop it."),
        Q("What does the writer mean by treating these ideas 'as engineering rather than as old-fashioned decoration'?",
          ("Old buildings should be decorated with engineering drawings.",
           "Features such as courtyards and screens should be valued for how they control heat, not only for how they look.",
           "Engineers should stop decorating buildings.",
           "Decoration matters more than engineering."), 1,
          "What is new is the willingness to treat them as engineering rather than as old-fashioned decoration.",
          "vocabulary",
          "The paragraph lists features that 'reduce the need for machines': their value is in what they do, not how they look."),
        Q("A designer is choosing how to cool a sunlit workshop. Which question best applies the final paragraph?",
          ("How much the machine costs.", "Could changing the shape of the roof shade the windows and reduce the cooling load?",
           "Which company makes the best machines.", "How old the design is."), 1,
          "it is worth asking whether the shape of the thing itself could do some of the work", "application",
          "Shaping the roof to reduce direct sunlight asks the structure to do part of the work before adding power."),
    )),
)
