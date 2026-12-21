"""Reading drafts, batch J (2026-12-21). Not live until approved."""
from __future__ import annotations

from ..round_bank import Passage as P
from ..round_bank import Question as Q


def _t(*paragraphs: str) -> str:
    return "\n\n".join(paragraphs)


ITEMS: tuple[P, ...] = (
    P("rd_used_books", "The second life of a textbook", _t(
        "At the end of every semester, piles of textbooks change hands outside colleges. Seniors sell to juniors, small shops buy and resell, and some books pass through four or five owners before they fall apart. This informal market rarely gets much attention, yet it saves students a great deal of money and quietly teaches some useful lessons about how prices are set.",
        "The price of a used book depends on more than its condition. A book that is still on the syllabus sells quickly and holds its value, while one replaced by a new edition may become almost worthless overnight, even if its content has barely changed. The timing matters too: a book sold at the start of a semester, when demand is high, fetches far more than the same book sold at the end, when every senior is trying to sell.",
        "Publishers know this well. Frequent new editions, with chapters rearranged and exercises renumbered, make older copies harder to use alongside a class that follows the new one. Students and teachers sometimes see this as a way to kill the used market. Publishers reply that new editions update content and fix errors. Both can be true, and the effect on a student's budget is the same either way.",
        "Used books also carry something new copies do not: the marks of earlier readers. Underlined passages, notes in the margin and a senior's summary written on the inside cover can save hours, or mislead badly if the earlier reader misunderstood. A used book is, in this sense, a conversation with someone who studied the same subject a year or two before.",
        "The market depends heavily on trust and information. Buyers cannot easily check whether pages are missing or whether the edition matches the syllabus, and sellers know more about the book than buyers do. This kind of gap, where one side knows more than the other, appears in many markets, from used cars to second-hand phones, and it explains why buyers often pay less than an honest seller's book is worth.",
        "Online groups and college notice boards have made the market more efficient. A student can now post a "
        "photograph, the edition number and the price, and reach potential buyers beyond their own class. "
        "Better information narrows the gap between buyer and seller, and prices settle closer to what the "
        "books are really worth. Some colleges also run book banks that lend textbooks for a semester for a "
        "small deposit.",
        "There is a small lesson in economics here, available to any student who has bought or sold a used book. Prices reflect timing, information and trust as much as the object itself. And a market that seems minor, carried out with cash on a pavement, can make a real difference to how much a degree costs and who can afford to study comfortably.",
    ), (
        Q("What is the passage mainly about?",
          ("Why students should buy only new textbooks.",
           "How the market for used textbooks works, and what it shows about prices, information and trust.",
           "Why publishers release new editions.",
           "How to write notes in a textbook."), 1,
          "Prices reflect timing, information and trust as much as the object itself.", "main_idea",
          "New editions and margin notes are parts of the story; the last paragraph states the lesson about timing, information and trust."),
        Q("According to the passage, when does a used book fetch more money?",
          ("At the end of a semester.", "At the start of a semester, when demand is high.",
           "After a new edition is released.", "When it is full of notes."), 1,
          "a book sold at the start of a semester, when demand is high, fetches far more", "detail",
          "It is stated in the second paragraph."),
        Q("Why might a buyer pay less than an honest seller's book is really worth?",
          ("Buyers always have little money.",
           "The buyer cannot easily check the book, so they pay less to allow for hidden problems.",
           "Honest sellers ask for less.", "Old books lose all their value."), 1,
          "Buyers cannot easily check whether pages are missing or whether the edition matches the syllabus, and "
          "sellers know more about the book than buyers do", "inference",
          "If a buyer cannot tell which copies have defects, the risk of a bad purchase may reduce the offer even "
          "for a sound copy."),
        Q("How does the writer present the debate about frequent new editions?",
          ("Publishers are clearly lying.",
           "Both sides may have a point, but the effect on a student's budget is the same.",
           "New editions are always needed.", "Students are wrong to complain."), 1,
          "Both can be true, and the effect on a student's budget is the same either way.", "attitude",
          "The writer gives both sides without choosing between them, then turns to the cost to students."),
        Q("Why does the writer call a used book 'a conversation with someone who studied the same subject'?",
          ("The seller explains the book when selling it.",
           "The earlier reader's underlining and notes pass on their thinking, whether helpful or mistaken.",
           "Students discuss books in class.",
           "The author answers questions."), 1,
          "Underlined passages, notes in the margin and a senior's summary written on the inside cover can save "
          "hours, or mislead badly if the earlier reader misunderstood.", "vocabulary",
          "The 'conversation' is with the earlier reader, through the marks they left."),
    )),
    P("rd_asking_questions", "The craft of asking a good question", _t(
        "Most interview advice is about answering questions, but the questions a candidate asks can matter just as much. Near the end of many interviews comes the invitation: 'Do you have any questions for us?' A surprising number of candidates say no, or ask something they could have found on the company's website in a minute. Both answers waste a chance to show how the candidate thinks.",
        "A good question shows preparation. 'What does your company do?' shows none. 'I read that your team moved its systems to the cloud last year; what was the hardest part of that move?' shows that the candidate has done some reading and is curious about the work itself. The second question also invites a real conversation, which interviewers tend to remember.",
        "A good question is also about something the candidate genuinely wants to know. Questions about what a typical week looks like for a new graduate, how feedback is given, or what separates people who do well in the role from those who struggle are useful to the candidate, and they reveal priorities that an interviewer is glad to see. Questions asked only to impress are easy to spot and rarely do.",
        "The same craft applies far beyond interviews. In class, a precise question such as 'why does this step use the inverse rather than the transpose?' is more useful than 'I didn't understand anything', because it shows exactly where the gap is and makes the answer easier to give. People who learn quickly are often those who have learned to ask questions that pinpoint their confusion.",
        "At work, clarifying questions save enormous amounts of time. Before starting a task, asking who it is for, what a good result looks like and when it is needed can prevent days of work on the wrong thing. Many new employees hesitate to ask, fearing they will look slow. Most managers would far rather answer three questions at the start than discover a misunderstanding at the end.",
        "Some questions are better avoided, at least early on. Asking about salary or leave in the first conversation can suggest that these are the candidate's main interests, though they are perfectly reasonable things to discuss once an offer is near. Questions that challenge an interviewer aggressively, or show that the candidate has not listened to what was said earlier, also tend to land badly.",
        "Preparing a few questions in advance is sensible, but the best questions often grow out of the conversation itself. A candidate who listens carefully and asks about something the interviewer mentioned, such as 'You said the team is growing; what kind of problems is it growing to solve?', shows attention as well as curiosity. In the end, a good question is a small proof that the candidate was thinking all along.",
    ), (
        Q("What is the passage mainly about?",
          ("Why candidates should not ask questions in interviews.",
           "Why asking good questions matters in interviews, study and work, and what makes a question good.",
           "How to negotiate a salary.",
           "Why managers dislike questions."), 1,
          "the questions a candidate asks can matter just as much", "main_idea",
          "The passage covers interviews, class and work, and what separates a good question from a poor one."),
        Q("Which question does the passage give as showing no preparation?",
          ("What was the hardest part of moving to the cloud?", "What does your company do?",
           "How is feedback given?", "What problems is the team growing to solve?"), 1,
          "'What does your company do?' shows none.", "detail",
          "The second paragraph contrasts it with the cloud question, which shows reading and curiosity."),
        Q("Why is 'I didn't understand anything' less useful than a precise question in class?",
          ("Teachers dislike long questions.",
           "It does not show where the gap is, so it is harder to answer.",
           "It is rude.", "It takes too long to say."), 1,
          "it shows exactly where the gap is and makes the answer easier to give", "inference",
          "The precise question is praised for pinpointing the gap; the vague one gives the teacher nothing to aim at."),
        Q("What is the writer's view of asking about salary?",
          ("It should never be discussed.",
           "It is reasonable, but better left until an offer is near than raised in the first conversation.",
           "It should be the first question asked.",
           "It shows the candidate is well prepared."), 1,
          "Asking about salary or leave in the first conversation can suggest that these are the candidate's main "
          "interests, though they are perfectly reasonable things to discuss once an offer is near", "attitude",
          "The sixth paragraph is about timing, not about whether salary may be discussed at all."),
        Q("An interviewer mentions that the team has just begun mentoring new recruits. Which follow-up best "
          "shows attention to that detail?",
          ("What is the salary for this role?", "How do mentors help new recruits tackle their first project?",
           "What does your company do?", "How many days of leave do I get?"), 1,
          "what kind of problems is it growing to solve?", "application",
          "Like the question about team growth, this question develops a detail just heard and asks about the "
          "work itself."),
    )),
    P("rd_crop_mix", "Why farmers do not grow just one crop", _t(
        "From a train window, a field of a single crop stretching to the horizon looks efficient. One crop means one set of tools, one kind of knowledge and one market to sell in. Yet many small farmers in India deliberately grow several crops on the same land, sometimes in the same field, and they often have good reasons. Their choices say a lot about how to live with uncertainty.",
        "The first reason is risk. A single crop can be ruined by one bad season, one pest or one collapse in "
        "its price. A farmer who grows a cereal, a pulse and a vegetable may still harvest two if a pest "
        "attacks just one. The total harvest in a good year may be a little lower than a single well-chosen "
        "crop would give, but a poor year for one crop can be less disastrous. For a family with very little "
        "money in reserve, avoiding disaster matters more than maximising the average.",
        "The second is the soil. Growing the same crop year after year can draw the same nutrients out of the "
        "soil and let pests that feed on that crop build up. Rotating crops, or growing some together, can "
        "break this cycle. For example, a pulse crop can leave nitrogen in its roots and other plant remains. "
        "As these break down in the soil, some of that nitrogen may become available to the next crop. The mix "
        "is not only a hedge against bad luck; it can make the land itself healthier.",
        "There is also the household to feed. A farmer who grows only a cash crop must buy almost all of the "
        "family's food, and is exposed if food prices rise while the crop's price falls. Growing some food "
        "crops alongside can reduce the family's dependence on market prices when those food crops do well. "
        "Many farmers keep a small patch for this purpose even when most of their land goes to a crop grown for "
        "sale.",
        "Specialising has real advantages too, and many farmers do it. A single crop can be cheaper to grow at scale, easier to sell in bulk and better suited to machines. Where irrigation is reliable, crop insurance is available and markets are close, the case for specialising grows stronger. The right mix depends on how much risk a farmer can afford to carry.",
        "Investors describe the same idea as diversification. Putting all of one's savings into a single company's shares can produce the highest return if that company does well, and the worst loss if it does not. Spreading savings across many investments gives up a little of the best case in exchange for protection against the worst. The farmer with three crops and the investor with many shares are solving the same problem.",
        "The lesson extends to careers and skills. A student who builds only one narrow skill may do brilliantly if demand for it stays high, and struggle if it falls. Building a few related skills, while still going deep in one, offers some of the farmer's protection. Diversifying is not about doing everything; it is about making sure that one bad season cannot ruin the whole harvest.",
    ), (
        Q("What is the passage mainly about?",
          ("Why farmers should grow only cash crops.",
           "Why many farmers grow several crops, and how the same idea of spreading risk applies to savings and careers.",
           "How trains help farmers.",
           "Why pulses are the best crop."), 1,
          "Their choices say a lot about how to live with uncertainty.", "main_idea",
          "The passage gives the farmers' reasons, then links them to investing and to careers."),
        Q("How can a pulse crop help the crop that follows it, according to the passage?",
          ("They keep pests away.", "Nitrogen in its plant remains may become available as they break down.",
           "They provide shade.", "They use less water."), 1,
          "As these break down in the soil, some of that nitrogen may become available to the next crop.", "detail",
          "The passage identifies nitrogen released from the remains of the previous crop as a possible benefit."),
        Q("Which consideration might make a household with very little money in reserve turn down a slightly "
          "higher average yield from a single crop?",
          ("Mixed crops are easier to sell.",
           "The family may be unable to absorb a season in which the single crop fails.",
           "The government requires it.", "Mixed crops grow faster."), 1,
          "For a family with very little money in reserve, avoiding disaster matters more than maximising the average.", "inference",
          "Without savings, one ruined season can be catastrophic, so protection against the worst year outweighs a better average."),
        Q("What is the writer's view of specialising in a single crop?",
          ("It is always a mistake.",
           "It has real advantages, and becomes more sensible where irrigation, insurance and markets reduce the risk.",
           "It is only for large companies.", "It should be banned."), 1,
          "Where irrigation is reliable, crop insurance is available and markets are close, the case for "
          "specialising grows stronger.", "attitude",
          "The fifth paragraph gives the case for specialising and the conditions that strengthen it."),
        Q("According to the last paragraph, what should a student do with their skills?",
          ("Learn as many unrelated skills as possible.",
           "Go deep in one skill while building a few related ones as protection.",
           "Focus on only one narrow skill.",
           "Avoid choosing any skill until after college."), 1,
          "Building a few related skills, while still going deep in one", "application",
          "The student keeps one area of depth while adding related skills that could help if demand changes. "
          "Trying to learn everything misses that balance."),
    )),
    P("rd_notes", "Notes by hand and notes by keyboard", _t(
        "In many lecture halls, a row of laptops glows while a few students write in notebooks. The laptop "
        "users can type almost every word the lecturer says. The notebook users cannot keep up and must decide "
        "what to write down. It seems obvious that the typists end up with better notes. Yet the student with a "
        "shorter set of notes may have done more work to understand the argument.",
        "The explanation lies in what each method makes the student do. Typing is fast enough to record a lecture nearly word for word, and that is exactly what many students do, transcribing without thinking much about meaning. Writing by hand is slower, so the writer is forced to listen, decide what matters, and put it in their own words. That act of choosing and rephrasing is itself a form of learning.",
        "Imagine a lecturer comparing two ways of scheduling a project. One student types every sentence of the "
        "comparison. Another writes a short heading for each method and notes the trade-off between them. The "
        "first student has more words to search later. The second has already had to decide which difference "
        "matters. A complete transcript can feel reassuring even if the student has yet to identify the point "
        "of the comparison.",
        "None of this means laptops are useless for notes. Typed notes are easier to search, edit, share and keep organised, and for students with certain disabilities they may be the only practical choice. The problem is not the keyboard itself but the temptation it creates. A student who types in their own words, summarising rather than transcribing, can gain much of the benefit of handwriting.",
        "The laptop also brings distraction. A notebook does not receive messages or open new tabs. A video "
        "playing on a laptop can draw the attention of the students sitting behind its owner as well as that of "
        "the owner. A device meant for notes easily becomes a window onto everything else.",
        "The most important step may come after the lecture rather than during it. Notes reviewed and rewritten within a day, with gaps filled and questions marked, are far more useful than notes that are never opened again. Whether a student writes or types, the learning happens in the effort to make sense of the material, and that effort can happen at any stage.",
        "For students preparing for interviews, the lesson is broader than note-taking. Recording information is not the same as understanding it. Highlighting a book, saving videos or copying solutions can feel productive while building little real knowledge. The methods that work tend to be the ones that force the mind to choose, summarise and explain, however slow they feel at the time.",
    ), (
        Q("What is the main idea of the passage?",
          ("Laptops should be banned from lectures.",
           "Writing by hand tends to help understanding because it forces choosing and rephrasing, and any method works better when it involves that effort.",
           "Typed notes are always better because they are longer.",
           "Students should not take notes at all."), 1,
          "That act of choosing and rephrasing is itself a form of learning.", "main_idea",
          "The fourth paragraph says laptops are not useless; the passage's point is the effort of processing, whatever the tool."),
        Q("According to the passage, what is one advantage of typed notes?",
          ("They help understanding more.", "They are easier to search, edit and share.",
           "They are always shorter.", "They prevent distraction."), 1,
          "Typed notes are easier to search, edit, share and keep organised", "detail",
          "It is stated in the fourth paragraph."),
        Q("Why might the student with fewer notes on scheduling find it easier to compare the methods immediately "
          "after class?",
          ("Shorter notes always contain fewer factual mistakes.",
           "Organising the contrast required identifying the crucial difference during the lecture.",
           "The lecturer gave that student an extra example.", "Typing prevents a student from organising ideas."), 1,
          "The second has already had to decide which difference matters.", "inference",
          "The student who identified the trade-off has already done part of the reasoning required for a comparison."),
        Q("Why does the writer mention the students sitting behind a laptop user?",
          ("To show that laptops can distract others nearby, not only their owners.",
           "To suggest that students should sit at the front.",
           "To argue that laptop screens are too bright.",
           "To show that students share notes."), 0,
          "A video playing on a laptop can draw the attention of the students sitting behind its owner as well as "
          "that of the owner.", "purpose",
          "The example widens the cost of distraction beyond the owner."),
        Q("A student types her notes in lectures. What does the passage suggest she do to learn more from them?",
          ("Switch to recording the lectures.",
           "Summarise in her own words while typing, and review and rewrite the notes within a day.",
           "Type even faster to catch every word.",
           "Delete the notes after the exam."), 1,
          "A student who types in their own words, summarising rather than transcribing, can gain much of the benefit of handwriting.",
          "application", "It combines the fourth paragraph's advice with the sixth's: review within a day."),
    )),
)
