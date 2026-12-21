"""Reading drafts, batch B (2026-12-21). Not live until approved."""
from __future__ import annotations

from ..round_bank import Passage as P
from ..round_bank import Question as Q


def _t(*paragraphs: str) -> str:
    return "\n\n".join(paragraphs)


ITEMS: tuple[P, ...] = (
    P("rd_targets", "When a measure becomes a target", _t(
        "Imagine a hospital that wants shorter waiting times in its emergency ward, so it starts publishing how "
        "long patients wait before they are first seen. Within months the figure improves. Then someone notices "
        "that patients are now being 'seen' quickly by a nurse who records their name and sends them back to "
        "the bench. The number has improved; the waiting has not. A figure that once revealed a problem may "
        "conceal it when improving the figure becomes the goal.",
        "The reason is not that people are dishonest. A number is chosen because it tracks something we care "
        "about, such as care, learning or quality. When a measure is well chosen and nobody is rewarded for the "
        "number itself, it tends to move with the thing it was meant to reflect. Once careers, bonuses or "
        "reputations depend on it, people find the cheapest way to move the number, and the cheapest way is "
        "rarely the one that improves the real thing.",
        "Examples are easy to find. A call centre judged on the length of its calls may hang up on difficult customers. A software team judged on the number of bugs it closes may close them without fixing them, or split one bug into five. A school judged only on its pass percentage may quietly discourage weaker students from sitting the exam at all. In each case the measure was reasonable until it was used as the goal.",
        "Students know a version of this from their own studies. A student who aims only at marks can learn exactly what the paper rewards and little else: the standard answers, the expected diagrams, the right keywords. The marks then say less than they appear to about what the student understands, which becomes painfully clear in an interview that asks a question in a slightly different way.",
        "Organisations have several defences. One is to use more than one measure, so that gaming one shows up in another; a call centre can watch both call length and whether customers have to call back. Another is to keep some measures for learning rather than reward, so that people have no reason to bend them. A third is simply to look, from time to time, at the work itself rather than at the numbers that describe it.",
        "None of these defences is perfect, because every measure leaves something out. The deeper lesson is about attitude. A number is a report from the field, useful exactly as long as nobody is trying to make it say something. The moment it becomes the thing to be won, it begins to describe the effort of winning rather than the world it was meant to show.",
        "This is worth remembering when we set targets for ourselves. Solving a hundred practice problems is a fine goal if the aim is to get better at problems. It becomes a poor one if we start picking the easiest hundred to reach the count. The count can still guide us, as long as we keep asking whether it still points at the thing we wanted.",
    ), (
        Q("Which statement best captures the main idea?",
          ("Numbers should never be used to judge performance.",
           "Once people are rewarded for a measure, they tend to move the number rather than the thing it was meant to show.",
           "Hospitals and call centres are usually dishonest.",
           "Students should ignore their marks."), 1,
          "A figure that once revealed a problem may conceal it when improving the figure becomes the goal.", "main_idea",
          "Every example shows a number improving while the real thing does not, once the number is rewarded. The passage still uses numbers ('the count can still guide us'), so 'never' goes too far, and it says the cause is not dishonesty."),
        Q("Once patients were 'seen' by a nurse who only recorded their names, what did the hospital's figure really show?",
          ("How long patients waited to be properly treated.",
           "How long it took for a name to be written down, which no longer reflected the real wait.",
           "How many nurses were on duty.",
           "How many patients left without being seen."), 1,
          "patients are now being 'seen' quickly by a nurse who records their name and sends them back to the bench.", "detail",
          "Being 'seen' came to mean having a name taken down, so the figure improved while the real wait did not."),
        Q("Why does the writer suggest a call centre should also watch 'whether customers have to call back'?",
          ("To find customers who enjoy calling.",
           "Unresolved problems from shorter calls might show up as more repeat calls.",
           "Because repeat calls are cheaper to answer.",
           "To reward staff who make long calls."), 1,
          "use more than one measure, so that gaming one shows up in another", "inference",
          "Customers whose problems remain unresolved may phone again. That makes callbacks a useful check on the "
          "incentive to end calls early."),
        Q("The writer calls a number 'a report from the field'. What does this mean here?",
          ("A summary of the targets managers want staff to reach.",
           "Information about how things actually are, which stays useful only while nobody is trying to push it.",
           "A figure that has to be checked by an inspector.",
           "A target set by managers."), 1,
          "A number is a report from the field, useful exactly as long as nobody is trying to make it say something.",
          "vocabulary",
          "The sentence explains its own phrase: the number reports what is happening, and stops doing so once people try to make it say something."),
        Q("A student sets a goal of reading a book a week to understand a subject. When does the target undermine "
          "the goal?",
          ("When the student reads two related books in one week.",
           "When the student picks only the shortest books to meet the count, regardless of relevance.",
           "When a difficult chapter takes a whole afternoon.",
           "When the student shares the count with friends."), 1,
          "It becomes a poor one if we start picking the easiest hundred to reach the count.", "application",
          "Choosing books only for length is like selecting the easiest practice problems. The count improves "
          "while learning may suffer."),
    )),
    P("rd_tacit", "What cannot be written down", _t(
        "Some skills fit neatly into a manual. The steps for changing a car tyre or setting up an email account "
        "can be written down, followed by a stranger and checked at the end. Other skills resist a complete "
        "written account. An experienced mechanic can hear what is wrong with an engine before opening the "
        "bonnet, and a senior doctor can sense that a patient is more ill than the test results suggest. Ask "
        "either of them to explain how, and the answer is usually vague.",
        "This kind of knowledge is sometimes called tacit knowledge: what we know but cannot fully say. It is built from thousands of small experiences, most of them forgotten individually, that together train the eye, ear and hand. The expert is not hiding anything. The knowledge simply lives in pattern recognition rather than in rules, and patterns do not translate easily into sentences.",
        "Consider how this works in a traditional apprenticeship. A young carpenter might learn about joints by "
        "working beside a master for years, watching, copying, being corrected, and slowly developing the same "
        "feel for wood. The master's comments were short and specific: 'too tight', 'feel that', 'listen'. They "
        "made sense only alongside the work itself.",
        "Modern workplaces still depend on this kind of learning, though they rarely call it apprenticeship. A new engineer learns how a team really reviews code, which shortcuts are tolerated and which are dangerous, and how to tell when a manager's 'fine' means 'not fine', mostly by watching others. Documentation helps, but it captures the rules that someone thought to write down, not the judgement that decides when the rules apply.",
        "This has consequences that are easy to overlook. When experienced people leave a company suddenly, they take a great deal with them that no handover note can replace. When everyone works alone, newcomers lose the chance to absorb how experts actually think. And when a skill is judged only by written tests, the tacit part, often the most valuable part, goes unmeasured and is easily undervalued.",
        "None of this makes manuals and courses pointless. They are an efficient way to pass on what can be said, and they free the learner's attention for what cannot. The best learning tends to combine both: enough explicit knowledge to know what to look for, and enough time near skilled people to see how they actually work, including how they make mistakes and recover from them.",
        "For a student about to start a first job, the practical advice is to seek out the second kind of learning on purpose. Sit with the person who fixes the hardest problems. Ask to watch rather than only to be told. Notice what they check first, what they ignore, and what makes them pause. Much of what makes them good will never appear in any document.",
    ), (
        Q("What is the passage mainly about?",
          ("Why manuals and online courses are useless.",
           "Knowledge that experts have but cannot fully put into words, and how it is passed on.",
           "How carpenters were trained in the past.",
           "Why experienced workers should never leave their jobs."), 1,
          "This kind of knowledge is sometimes called tacit knowledge: what we know but cannot fully say.", "main_idea",
          "The passage defines tacit knowledge, shows how it was and is learned, and gives advice for gaining it. The sixth paragraph says manuals are not pointless, and carpentry is only one example."),
        Q("According to the passage, why can't experts easily explain their skill?",
          ("They want to protect their jobs.", "Their knowledge lives in pattern recognition rather than in rules.",
           "They were never taught any rules.", "Their skill is too simple to describe."), 1,
          "The knowledge simply lives in pattern recognition rather than in rules", "detail",
          "The second paragraph says this directly, and adds that the expert is not hiding anything."),
        Q("Why were the master carpenter's comments 'short and specific'?",
          ("He was impatient with his apprentices.",
           "They pointed at what the apprentice was doing at that moment, which is where such knowledge can be shown.",
           "He could not read or write.",
           "Long explanations were not allowed in workshops."), 1,
          "They made sense only alongside the work itself.", "inference",
          "Tacit knowledge cannot be fully said, so the master points at the work in front of them; his words made sense only beside it."),
        Q("Why does the writer mention a manager's 'fine' that means 'not fine'?",
          ("To criticise managers who are unclear.",
           "As an example of something a newcomer learns by watching, not from documentation.",
           "To show that engineers dislike code reviews.",
           "To argue that managers should write more documents."), 1,
          "how to tell when a manager's 'fine' means 'not fine', mostly by watching others", "purpose",
          "It is one of three things the fourth paragraph says a new engineer learns by watching, which documentation does not capture."),
        Q("A student joining a company wants the second kind of learning the passage describes. What should she do?",
          ("Read every page of the company's internal site before asking anything.",
           "Ask to sit with the person who solves the hardest problems and watch how they work.",
           "Work alone so as not to disturb senior colleagues.",
           "Take a written test on the company's processes."), 1,
          "Sit with the person who fixes the hardest problems.", "application",
          "This is the last paragraph's own advice; working alone is what the fifth paragraph says costs newcomers this learning."),
    )),
    P("rd_explaining", "The zip test", _t(
        "Most people are confident that they understand how everyday objects work: a zip, a flush toilet, a "
        "bicycle, a ceiling fan. Ask them to rate their understanding and they will rate it fairly high. Then "
        "ask them to explain, step by step, exactly how a zip joins two pieces of cloth, and the confidence may "
        "fade as soon as they have to describe the path of the teeth through the slider. Psychologists call "
        "this gap the illusion of explanatory depth.",
        "The illusion arises because familiarity feels like understanding. We have used zips thousands of times, we know what they look like and what they do, and that rich store of experience gives a feeling of knowing. But knowing what something does is very different from knowing how it does it. The feeling is built from the first kind of knowledge and mistaken for the second.",
        "The interesting part is how quickly the illusion breaks once we try to explain. Saying the steps out loud forces us to supply the links between them, and the missing links become obvious. People who have just tried to explain a zip usually lower their own rating of their understanding, without anyone telling them they were wrong. The attempt itself does the teaching.",
        "The same illusion appears with ideas, not only objects. Many people feel they understand how a library "
        "lending policy, a waiting list or a timetable works, until asked to explain the mechanism in detail. "
        "The illusion seems to prop up people's certainty about their opinions as well. After struggling to "
        "explain how a policy would work, people often hold their views on it a little less firmly.",
        "For students, this has a direct practical use. Reading a chapter again feels productive because the material becomes familiar, and familiarity feels like understanding. A much stronger check is to close the book and explain the idea aloud, or on paper, as if to a friend who knows nothing about it. Wherever the explanation stalls, there is a gap that rereading would have hidden.",
        "Interviews exploit this without saying so. An interviewer who asks 'how does a hash map handle "
        "collisions?' or 'what happens when you type a web address into a browser?' is not looking for a "
        "definition. They are checking whether the candidate's understanding has depth or only familiarity. "
        "Practising an explanation can help candidates notice missing links before they face that kind of "
        "question in an interview.",
        "The habit is uncomfortable at first, because it reveals how much we did not know. But that discomfort is far better felt at a desk than in an interview room. And there is a pleasant side to it: the gaps found this way are usually small and quick to fill, once we know exactly where they are.",
    ), (
        Q("What is the central idea of the passage?",
          ("Most people do not know how a zip works, which is a serious problem.",
           "Familiarity can feel like understanding, and trying to explain something exposes the difference.",
           "Interviewers ask unfair questions to confuse candidates.",
           "Reading a chapter several times is the best way to prepare."), 1,
          "Saying the steps out loud forces us to supply the links between them, and the missing links become obvious.", "main_idea",
          "The zip is only the opening example; the passage is about mistaking familiarity for understanding, and using explanation to expose it. The fifth paragraph argues against rereading as a check."),
        Q("What happens, according to the passage, when people try to explain how a zip works?",
          ("They usually explain it correctly.",
           "They often lower their own rating of their understanding, without being told they were wrong.",
           "They refuse to continue.", "They become more confident."), 1,
          "People who have just tried to explain a zip usually lower their own rating of their understanding, "
          "without anyone telling them they were wrong.",
          "detail", "It is stated in the third paragraph: 'the attempt itself does the teaching'."),
        Q("Why might people hold their opinions on a policy 'a little less firmly' after explaining how it would work?",
          ("They have been told that their opinion is wrong.",
           "Struggling to explain the mechanism shows them they understood it less well than they thought.",
           "They have learned that policies never work.",
           "They want to agree with the person asking."), 1,
          "After struggling to explain how a policy would work, people often hold their views on it a little less firmly.",
          "inference",
          "It is the same discovery as with the zip: the explanation exposes gaps, and certainty falls along with the illusion of understanding. Nobody tells them they are wrong."),
        Q("In the sixth paragraph, 'interviews exploit this' means that interviews:",
          ("take unfair advantage of nervous candidates.",
           "use the gap between familiarity and real understanding to test candidates.",
           "are designed to make candidates feel foolish.",
           "copy their questions from psychology experiments."), 1,
          "They are checking whether the candidate's understanding has depth or only familiarity.", "vocabulary",
          "'This' is the illusion of explanatory depth, and 'exploit' here means make use of: the questions ask for the how, which familiarity alone cannot supply."),
        Q("How does the writer present the discomfort of explaining things aloud?",
          ("As a reason to avoid the habit.",
           "As unpleasant but worth it, since the gaps it reveals are usually small and quick to fill.",
           "As a sign that the student is not suited to the subject.",
           "As something only interviewers should make candidates feel."), 1,
          "that discomfort is far better felt at a desk than in an interview room. And there is a pleasant side "
          "to it: the gaps found this way are usually small and quick to fill, once we know exactly where they "
          "are.", "attitude",
          "The last paragraph admits the discomfort and then gives two reasons to accept it: better at a desk than in an interview, and the gaps are small once found."),
    )),
    P("rd_small_teams", "Why small teams move faster", _t(
        "When a project falls behind, adding more people seems the natural fix. More hands should mean more "
        "work done. Yet anyone who has worked on a group assignment knows that a team of eight rarely finishes "
        "twice as fast as a team of four. Sometimes it finishes later. The reason lies less in effort than in "
        "arithmetic: the number of possible pairs grows much faster than the team itself.",
        "Consider the links between people. Two people have one link to maintain. Four people have six possible "
        "pairs. Eight people have twenty-eight. Each link is a potential channel for information, decisions and "
        "misunderstandings. The cost is especially high if each person must coordinate directly with every "
        "other member. As the team grows, more and more of each person's day goes into keeping these channels "
        "working, and less into the work itself.",
        "Adding people to a late project has a further cost. Newcomers must be taught how the project works, "
        "and the people who teach them are usually the ones who know it best, which means the most productive "
        "members slow down just when speed is needed. On a software project close to its deadline, there may be "
        "too little time left to recover the hours spent on training.",
        "Small teams avoid much of this. With four or five people, everyone can know what everyone else is doing without a meeting. Decisions can be made in a short conversation. Responsibility is clear, because there are few places for a task to fall between. Many companies deliberately keep teams small and split large projects into pieces that small teams can own from start to finish.",
        "This does not mean that big projects can be done by a handful of people. Building a metro line or a "
        "national payments system can require a large workforce. The point is how those people are organised. "
        "Large projects that go well tend to be divided into parts with clear boundaries, so that most "
        "communication happens inside small groups and only a few well-defined messages pass between them.",
        "The same thinking applies to student projects. A group of six often works best as two groups of three, each owning a clear part with an agreed way of handing work over. One person should be responsible for how the parts fit together. The group meeting, instead of being a long discussion of everything, becomes a short check that the pieces still match.",
        "Growth is not the enemy. A team should grow when there is genuinely more work than it can carry. But the decision to add people should count the cost of the new conversations as well as the benefit of the new hands. The question is not only 'how much more can we do?' but 'how much more will we have to talk?'",
    ), (
        Q("What is the passage mainly about?",
          ("Why large projects always fail.",
           "Why adding people often slows a team down, and how to organise work so that it does not.",
           "Why group assignments should be stopped.",
           "How metro lines are built."), 1,
          "the decision to add people should count the cost of the new conversations as well as the benefit of "
          "the new hands", "main_idea",
          "More people bring skills but also extra coordination. Small groups with clear boundaries help manage "
          "this cost."),
        Q("How many possible pairs does the passage say a team of eight has?",
          ("Eight", "Sixteen", "Twenty-eight", "Sixty-four"), 2,
          "Eight people have twenty-eight.", "detail", "It is stated in the second paragraph."),
        Q("Which cost might a manager overlook when counting the productive hours available after a group of new "
          "recruits arrives?",
          ("The cost of replacing workers who resign because the group has grown.",
           "The time experienced workers will spend training the recruits.",
           "The time recruits will spend rewriting all previous work.",
           "The loss of access to the original project files."), 1,
          "the people who teach them are usually the ones who know it best", "inference",
          "Teaching takes the most productive members away from the work just when speed is needed."),
        Q("Why does the writer mention building a metro line or a national payments system?",
          ("To show that small teams can build anything.",
           "To show that big projects do need many people, so the real question is how they are organised.",
           "To criticise government projects.",
           "To give examples of projects that failed."), 1,
          "Building a metro line or a national payments system can require a large workforce. The point is how "
          "those people are organised.", "purpose",
          "The paragraph opens by limiting the argument ('This does not mean ...') and uses the examples to move the question from how many people to how they are organised."),
        Q("A group of six students is struggling to finish a project. What would the writer suggest?",
          ("Add two more students to the group.",
           "Split into two groups of three with clear parts, and make one person responsible for how the parts fit.",
           "Hold a long meeting every day to discuss everything.",
           "Let each student work on the whole project alone."), 1,
          "A group of six often works best as two groups of three, each owning a clear part with an agreed way of "
          "handing work over. One person should be responsible for how the parts fit together.", "application",
          "This is the sixth paragraph's own advice; adding people is what the passage warns against."),
    )),
)
