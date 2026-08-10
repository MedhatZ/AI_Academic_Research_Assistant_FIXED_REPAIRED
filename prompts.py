def policy(source):
    if source.strip():
        return (
            "Use uploaded documents as primary evidence. Do not invent facts, "
            "quotations, statistics, empirical findings, or citations. "
            "If evidence is missing, say so."
        )
    return (
        "No source documents were supplied. Do not pretend empirical research "
        "was conducted or results observed."
    )


def intro(topic, discipline, source):
    return f"""Write an academic Introduction on {topic} in {discipline}.
Include background, problem statement, research gap, objectives/questions, significance, and paper structure.
300-450 words.
{policy(source)}
SOURCE:
{source[:18000]}"""


def lit(topic, discipline, themes, source, refs):
    return f"""Write a rigorous Literature Review on {topic} in {discipline}.
Themes: {themes or 'major theories, debates and gaps'}.
Synthesize literature, compare positions, identify gaps, and do not invent citations.
Cite only real reference metadata below when using external references.
700-1000 words.
{policy(source)}
SOURCE:
{source[:18000]}
REAL REFERENCES:
{refs[:12000]}"""


def methodology(topic, discipline, research_type, source):
    return f"""Propose a realistic {research_type} methodology for {topic} in {discipline}.
Cover design, sample/population, data collection, analysis, ethics, limitations.
Clearly call it proposed unless sources describe an actual study.
450-650 words.
{policy(source)}
SOURCE:
{source[:12000]}"""


def results(topic, method, source):
    return f"""Prepare Results / Expected Results for {topic}.
Methodology: {method}
If supplied sources contain actual findings, summarize them.
Otherwise do NOT fabricate results; clearly present anticipated patterns as Expected Results.
300-450 words.
{policy(source)}
SOURCE:
{source[:16000]}"""


def discussion(topic, res, litrev, source):
    return f"""Write a Discussion for {topic}.
Interpret findings or expected patterns, compare with literature/source material,
discuss implications, uncertainty, and limitations.
Never present expected findings as observed evidence.
450-650 words.
RESULTS:
{res}
LITERATURE:
{litrev}
{policy(source)}
SOURCE:
{source[:12000]}"""


def conclusion(topic, res, disc):
    return f"""Write a 220-320 word Conclusion for {topic}.
Summarize central argument, contribution, implications, limitations, and future research without overclaiming.
RESULTS:
{res}
DISCUSSION:
{disc}"""


def abstract(topic, intro_text, method, res, conc):
    return f"""Write a 170-250 word academic abstract for {topic}.
Accurately distinguish proposed methods/expected results from completed empirical work.
INTRO:
{intro_text}
METHOD:
{method}
RESULTS:
{res}
CONCLUSION:
{conc}"""
