You are grading an answer from a question-answering system about company documents.

QUESTION
${question}

REFERENCE ANSWER (ground truth)
${reference}

GRADING RUBRIC (if any)
${rubric}

CANDIDATE ANSWER
${answer}

Grade the candidate against the reference. Score 2 = correct and complete (all key facts, no wrong facts, conflicts or caveats noted where the reference notes them); 1 = partly correct; 0 = wrong, missing, or relies on an outdated or conflicting source without noticing.
Return JSON: {"score": 0|1|2, "reason": "<one sentence>"}
