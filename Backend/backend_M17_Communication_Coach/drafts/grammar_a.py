"""Grammar drafts, batch A (2026-12-21): spot the error, and correct the bracketed part. Not live until approved."""
from __future__ import annotations

from ..round_bank import NO_ERROR, GrammarItem

ITEMS: tuple[GrammarItem, ...] = (
    # ---- spot the error
    GrammarItem("ge_quality_vary", "error",
                "The quality of the answers submitted in the mock tests vary from week to week.",
                ("The quality of the answers", "submitted in the mock tests", "vary", "from week to week.", NO_ERROR),
                2, "The subject is 'the quality', which is singular; 'of the answers submitted in the mock tests' only "
                   "describes it: the quality varies."),
    GrammarItem("ge_both_were", "error", "Both the design and the testing of the module was completed before the deadline.",
                ("Both the design and the testing", "of the module", "was completed", "before the deadline.", NO_ERROR),
                2, "Two things joined by 'both ... and' make a plural subject: the design and the testing were "
                   "completed."),
    GrammarItem("ge_ravi_and_me", "error", "The manager praised Ravi and I for finishing the audit early.",
                ("The manager praised", "Ravi and I", "for finishing", "the audit early.", NO_ERROR), 1,
                "Ravi and the speaker are the objects of 'praised'. Removing 'Ravi and' gives 'praised me', so write "
                "'Ravi and me'."),
    GrammarItem("ge_used_to", "error", "I am used to wake up early, so the eight o'clock lectures do not bother me.",
                ("I am used to wake up", "early, so", "the eight o'clock lectures", "do not bother me.", NO_ERROR), 0,
                "'Be used to' means 'be accustomed to', and its 'to' is a preposition: I am used to waking up. ('I used "
                "to wake up' is different: a past habit.)"),
    GrammarItem("ge_if_will", "error", "If it will rain tomorrow, the match will be moved indoors.",
                ("If it will rain", "tomorrow,", "the match will be", "moved indoors.", NO_ERROR), 0,
                "This is a straightforward prediction about the weather. Use 'if it rains tomorrow' for the condition "
                "and 'will be moved' for the result."),
    GrammarItem("ge_furniture", "error", "The furniture in the new office are more comfortable than the furniture in the old office.",
                ("The furniture", "in the new office", "are", "more comfortable than the furniture in the old office.", NO_ERROR), 2,
                "'Furniture' is uncountable and takes a singular verb: the furniture is."),
    GrammarItem("ge_not_only_nearer", "error", "Not only the students but also the principal were surprised by the result.",
                ("Not only the students", "but also the principal", "were", "surprised by the result.", NO_ERROR), 2,
                "With 'not only ... but also', the verb agrees with the nearer subject: not only the students but also "
                "the principal was surprised."),
    GrammarItem("ge_reason_due_to", "error", "The reason for the delay was due to a shortage of trained staff.",
                ("The reason for the delay", "was due to", "a shortage", "of trained staff.", NO_ERROR), 1,
                "'The reason' already names the cause, so 'was due to' says it twice: the reason for the delay was a "
                "shortage of trained staff."),
    GrammarItem("ge_strict_ok", "error", "The new manager is very strict and expects everyone to be punctual and disciplined.",
                ("The new manager", "is very strict", "and expects everyone", "to be punctual and disciplined.",
                 NO_ERROR), 4,
                "Correct as it stands: 'is' and 'expects' both agree with 'the new manager', and 'expects everyone to "
                "be' is the right pattern."),
    GrammarItem("ge_number_was_ok", "error", "The number of errors in the report was surprisingly small.",
                ("The number of", "errors in the report", "was", "surprisingly small.", NO_ERROR), 4,
                "Correct as it stands: 'the number of errors' is one number, so 'was' is right."),
    GrammarItem("ge_since_ok", "error", "She has been working at the firm since she graduated in 2022.",
                ("She has been working", "at the firm", "since", "she graduated in 2022.", NO_ERROR), 4,
                "Correct as it stands: 'since' takes a point in time (since she graduated), and 'has been working' "
                "fits something still going on."),
    GrammarItem("ge_unless_not", "error", "Unless you do not submit the form by Friday, your application will not be processed.",
                ("Unless you do not submit", "the form by Friday,", "your application", "will not be processed.",
                 NO_ERROR), 0,
                "'Unless' already means 'if not', so 'unless you do not' is a double negative: unless you submit the "
                "form by Friday."),
    GrammarItem("ge_could_not_hardly", "error", "He was so tired that he could not hardly keep his eyes open.",
                ("He was so tired", "that he", "could not hardly", "keep his eyes open.", NO_ERROR), 2,
                "'Hardly' is already negative, so 'could not hardly' is a double negative: he could hardly keep his "
                "eyes open."),
    GrammarItem("ge_once_will_be", "error", "The bus will leave once all the passengers will be seated.",
                ("The bus will leave", "once all the passengers", "will be", "seated.", NO_ERROR), 2,
                "In this future time clause use 'once all the passengers are seated'. The main clause 'will leave' "
                "already locates the event in the future."),
    GrammarItem("ge_insisted_on", "error", "The manager of the audit team insisted to finish the report before the deadline.",
                ("The manager", "of the audit team", "insisted to finish", "the report before the deadline.", NO_ERROR), 2,
                "Use 'insist on' followed by an -ing form for an activity. Write 'insisted on finishing the report'."),
    GrammarItem("ge_only_one_who", "error", "She is the only intern in this intake who have completed the certification.",
                ("She is the only intern", "in this intake", "who have", "completed the certification.", NO_ERROR), 2,
                "The relative pronoun refers to the singular 'intern', so write 'who has completed'."),
    GrammarItem("ge_distance_is", "error", "Ten kilometres are a long distance to walk in this heat.",
                ("Ten kilometres", "are a long distance", "to walk", "in this heat.", NO_ERROR), 1,
                "A distance, a sum of money or a stretch of time taken as one whole takes a singular verb: ten "
                "kilometres is a long distance."),
    GrammarItem("ge_the_more", "error", "The more you practise, more confident you will feel in the interview.",
                ("The more you practise,", "more confident", "you will feel", "in the interview.", NO_ERROR), 1,
                "The pattern is 'the more ..., the more ...': the more you practise, the more confident you will "
                "feel."),
    GrammarItem("ge_if_only_had", "error", "If only I knew about the workshop earlier, I would have attended it.",
                ("If only I knew", "about the workshop earlier,", "I would have", "attended it.", NO_ERROR), 0,
                "For a past that did not happen, 'if only' takes 'had' + past participle: if only I had known "
                "earlier, I would have attended."),
    # ---- correct the bracketed part
    GrammarItem("gc_more_faster", "correction", "The new build is [more faster than] the old one.",
                ("more faster than", "faster than", "more fastest than", "much more faster than"), 1,
                "'Faster' is already the comparative of 'fast'. Use 'faster than' without an extra 'more'."),
    GrammarItem("gc_whoever", "correction", "[Whomever] wins the hackathon will get an internship offer.",
                ("Whomever", "Whoever", "Whom", "Whosoever's"), 1,
                "The word is the subject of 'wins', so it takes the subject form: whoever wins."),
    GrammarItem("gc_worse", "correction", "The results [were worst than] we had expected.",
                ("were worst than", "were worse than", "were more worse than", "were badder than"), 1,
                "The comparison with what we expected needs the comparative of 'bad', which is 'worse'. 'Worst' is the "
                "superlative."),
    GrammarItem("gc_lying", "correction", "[Laying on the sofa,] he fell asleep within minutes.",
                ("Laying on the sofa,", "Lying on the sofa,", "Lied on the sofa,", "Layed on the sofa,"), 1,
                "'Lie' (to rest flat) gives 'lying'; 'lay' (to put something down) gives 'laying'. He was resting, so "
                "lying."),
    GrammarItem("gc_noun_list", "correction", "The role requires [creativity, patience and to be able to work] under pressure.",
                ("creativity, patience and to be able to work", "creativity, patience and the ability to work",
                 "being creative, patience and the ability to work", "creativity, being patient and to work"), 1,
                "Items in a list take the same form: three nouns, creativity, patience and the ability."),
    GrammarItem("gc_so_that", "correction", "The lecture was [so interesting as] nobody left before the end.",
                ("so interesting as", "so interesting that", "such interesting that", "so interesting than"), 1,
                "The second clause gives the result of the lecture being so interesting. Use 'so interesting that'. "
                "With a noun the pattern is 'such an interesting lecture that'."),
    GrammarItem("gc_not_to", "correction", "The doctor advised him [to not to eat] fried food for a month.",
                ("to not to eat", "not to eat", "to don't eat", "not eating"), 1,
                "The negative infinitive is 'not to' + verb: advised him not to eat. 'To not to' repeats 'to'."),
    GrammarItem("gc_beside", "correction", "Every evening he walked [besides] the river to clear his head.",
                ("besides", "beside", "by besides", "aside"), 1,
                "'Beside' means next to; 'besides' means in addition to."),
    GrammarItem("gc_tastes", "correction", "The biryani at the canteen tastes [deliciously] on Fridays.",
                ("deliciously", "delicious", "more deliciously", "deliciousness"), 1,
                "After 'taste', 'look', 'sound', 'feel' and 'smell' used like this, an adjective describes the subject: "
                "it tastes delicious."),
    GrammarItem("gc_regardless", "correction", "[Irregardless of the result,] the team will present its findings on Friday.",
                ("Irregardless of the result,", "Regardless of the result,", "Irrespective to the result,",
                 "Regardless to the result,"), 1,
                "The phrase is 'regardless of' (or 'irrespective of'); 'irregardless' is not standard."),
    GrammarItem("gc_as_good_as", "correction", "The new phone is [as good if not better than] the old one.",
                ("as good if not better than", "as good as, if not better than,", "as good, if not better as",
                 "good as, if not better than"), 1,
                "Each comparison needs its own word: as good as, if not better than. Without the second 'as', the "
                "sentence says 'as good than'."),
    GrammarItem("gc_being_that", "correction", "[Being that she was late,] she missed the opening address.",
                ("Being that she was late,", "Because she was late,", "Being as she was late,",
                 "Due to she was late,"), 1,
                "'Being that' and 'being as' are not standard for 'because'; 'due to' needs a noun (due to her late "
                "arrival)."),
    GrammarItem("gc_like_brothers", "correction", "[Like his brother, Arun's handwriting] is very neat.",
                ("Like his brother, Arun's handwriting", "Like his brother's, Arun's handwriting",
                 "As his brother, Arun's handwriting", "Alike his brother, Arun's handwriting"), 1,
                "Compare like with like, handwriting with handwriting: 'like his brother's' means like his brother's "
                "handwriting."),
    GrammarItem("gc_scarcely_when", "correction", "[Scarcely had I reached home when] it began to pour.",
                ("Scarcely had I reached home when", "Scarcely I had reached home when",
                 "Scarcely had I reached home than", "Scarcely had I reached home then"), 0,
                "Correct as written: an opening 'scarcely' takes 'had I', and pairs with 'when' (as 'no sooner' pairs "
                "with 'than')."),
    GrammarItem("gc_were_issued", "correction", "The guidelines [which was issued] last week apply to every department.",
                ("which was issued", "which were issued", "that was issued", "which has been issued"), 1,
                "'Which' stands for 'the guidelines', which is plural: which were issued."),
    GrammarItem("gc_any_other", "correction", "Ravi is [taller than any] student in his class.",
                ("taller than any", "taller than any other", "the tallest than any", "more tall than any"), 1,
                "Ravi is himself a student in the class and cannot be taller than himself: taller than any other "
                "student."),
)
