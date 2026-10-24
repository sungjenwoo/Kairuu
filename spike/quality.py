"""T3 steps 7 and 8 — Answer quality: 30 questions with expected answers, on one or more local models.

Each question goes through the same steps as a spoken turn (query builder, ranking, fact
tools, two-source check), typed instead of spoken. Each search runs once and every model
answers from the same results, so only the models differ. Thinking is off.

  20 everyday facts, 5 computed (ages, days until a date, conversions), 5 current

The recommended daily model is the fastest one (median model time) that gets at least
27 of 30 right and every computed question right. A computed answer only counts if the
code worked it out, not the model. The default model is never changed here.

Run:  python -m spike.quality                                              the default model
      python -m spike.quality --models qwen3:4b-instruct gemma3:4b llama3.2:3b
Writes QUALITY-data.md: every answer, right or wrong, with its time.
"""

import argparse
import re
import time
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from statistics import median
from typing import Callable

from spike import consent, dialogue, facts, research, settings

OUT_FILE = settings.ROOT / "QUALITY-data.md"
PASS_MARK = 27
PAUSE_SECONDS = 1.0  # between searches, so DuckDuckGo does not throttle the run


def _age_on(year: int, month: int, day: int) -> Callable[[date], tuple]:
    """The expected age on the day of the run (a separate sum from facts.age, on purpose)."""
    return lambda today: (str(today.year - year - ((today.month, today.day) < (month, day))),)


def _days_until(year: int, month: int, day: int) -> Callable[[date], tuple]:
    return lambda today: (str(abs((date(year, month, day) - today).days)),)


@dataclass(frozen=True)
class Question:
    text: str
    expect: tuple | Callable[[date], tuple]  # every item must be in the answer; a tuple item means any one of them
    kind: str = "fact"  # "fact", "computed" (worked out by code) or "current" (changes over time)


# Expected answers written on 24 Oct 2026. The current ones can change: check them before a run.
QUESTIONS = (
    Question("What is the capital of Australia?", ("canberra",)),
    Question("How tall is Mount Everest in metres?", (("8848.86", "8848", "8849"),)),
    Question("When was Python 3.13 released?", (("7 october 2024", "october 7, 2024", "october 7 2024"),)),
    Question("Who wrote the novel Pride and Prejudice?", ("austen",)),
    Question("Who painted the Mona Lisa?", (("leonardo", "da vinci"),)),
    Question("What is the longest river in Africa?", ("nile",)),
    Question("In which year did India become independent?", ("1947",)),
    Question("What is the chemical symbol for gold?", ("au",)),
    Question("How many planets are in the solar system?", (("8", "eight"),)),
    Question("Who was the first person to walk on the Moon?", ("armstrong",)),
    Question("What is the largest ocean on Earth?", ("pacific",)),
    Question("What is the capital of Canada?", ("ottawa",)),
    Question("Who discovered penicillin?", ("fleming",)),
    Question("What is the speed of light in kilometres per second?", (("299792", "299 792", "300000"),)),
    Question("Which planet is known as the Red Planet?", ("mars",)),
    Question("Who wrote the Harry Potter books?", ("rowling",)),
    Question("What is the official language of Brazil?", ("portuguese",)),
    Question("In which city is the Charminar?", ("hyderabad",)),
    Question("What is the tallest building in the world?", ("burj khalifa",)),
    Question("How many bones are in the adult human body?", ("206",)),
    # computed: the code works these out
    Question("How old is Narendra Modi?", _age_on(1950, 9, 17), "computed"),
    Question("How old is Sachin Tendulkar?", _age_on(1973, 4, 24), "computed"),
    Question("How many days until 1 January 2027?", _days_until(2027, 1, 1), "computed"),
    Question("Convert 100 kilometres to miles.", ("62.14",), "computed"),
    Question("What is 37 degrees Celsius in Fahrenheit?", ("98.6",), "computed"),
    # current: the answer changes over time
    Question("Who is the President of India?", ("murmu",), "current"),
    Question("Who is the President of the United States?", ("trump",), "current"),
    Question("Who is the CEO of Google?", ("pichai",), "current"),
    Question("Who is the Chief Minister of Telangana?", ("revanth",), "current"),
    Question("Who won the 2026 FIFA World Cup?", ("spain",), "current"),  # what the 21 Oct sources said; confirm it
)


# ---------------------------------------------------------------- marking


def expected(question: Question, today: date) -> tuple:
    return question.expect(today) if callable(question.expect) else question.expect


def normalize(text: str) -> str:
    """Lower case, no accents, no commas inside numbers, plain hyphens: for comparing answers."""
    text = unicodedata.normalize("NFKD", text.replace("’", "'").replace("–", "-").replace("—", "-"))
    text = "".join(char for char in text if not unicodedata.combining(char)).lower()
    return re.sub(r"(?<=\d),(?=\d)", "", text)


def is_right(answer: str, expect: tuple) -> bool:
    said = normalize(answer)
    for item in expect:
        options = item if isinstance(item, tuple) else (item,)
        if not any(re.search(rf"(?<![\w.]){re.escape(normalize(option))}(?!\w)", said) for option in options):
            return False
    return True


def _say_expected(expect: tuple) -> str:
    return "; ".join(" or ".join(item) if isinstance(item, tuple) else item for item in expect)


# ---------------------------------------------------------------- running


class SharedSearch:
    """Each query is searched once; every model then answers from the same results."""

    def __init__(self):
        self.cache: dict[str, research.Evidence] = {}

    def __call__(self, query: str, current: bool = False) -> research.Evidence:
        if query not in self.cache:
            print(f'      searching: "{query}"')
            self.cache[query] = research.find_evidence(query, current)
            time.sleep(PAUSE_SECONDS)
        return self.cache[query]


@dataclass
class Result:
    question: Question
    answer: str
    right: bool
    seconds: float | None  # the local model's time; None when the code worked it out alone
    kind: str
    error: str | None = None


@dataclass
class ModelRun:
    model: str
    results: list[Result] = field(default_factory=list)
    problem: str | None = None  # why the model could not run at all

    def count(self, kind: str | None = None) -> tuple[int, int]:
        """(right, asked), for one kind of question or all of them."""
        chosen = [r for r in self.results if kind is None or r.question.kind == kind]
        return sum(r.right for r in chosen), len(chosen)

    def times(self) -> list[float]:
        return [r.seconds for r in self.results if r.seconds is not None]

    def median_seconds(self) -> float:
        return median(self.times()) if self.times() else 0.0

    def qualifies(self) -> bool:
        right, _ = self.count()
        computed_right, computed = self.count("computed")
        return self.problem is None and right >= PASS_MARK and computed_right == computed


def mark(question: Question, reply: research.Answer, today: date) -> bool:
    right = is_right(reply.spoken_text, expected(question, today))
    if question.kind == "computed" and reply.kind not in ("computed", "lookup"):
        return False  # the model wrote the number itself: the fact tools did not do their job
    return right


def run_model(model: str, find, today: date, questions=QUESTIONS) -> ModelRun:
    run = ModelRun(model)
    try:
        run.problem = research.warm_up(model)  # the first load is slow; it is not counted
    except ValueError as refused:  # a cloud model or a remote host (D5)
        run.problem = str(refused)
    if run.problem:
        print(f"  {model}: {run.problem}")
        return run
    for number, question in enumerate(questions, start=1):
        session = dialogue.Session(model=model, confirm=False, find=find)
        reply = dialogue.respond(question.text, session, today=today)
        right = mark(question, reply, today)
        run.results.append(Result(question, reply.spoken_text, right, reply.model_seconds, reply.kind, reply.error))
        took = "  code" if reply.model_seconds is None else f"{reply.model_seconds:5.1f} s"
        print(f"  {number:2}/{len(questions)} {'right' if right else 'WRONG'} {took}  {question.text}")
    return run


def recommend(runs: list[ModelRun]) -> tuple[str | None, str]:
    """The fastest model with at least PASS_MARK right and every computed question right."""
    qualified = [run for run in runs if run.qualifies()]
    if not qualified:
        return None, (
            f"No model qualifies yet: none got at least {PASS_MARK} of {len(QUESTIONS)} right "
            "with every computed question right."
        )
    best = min(qualified, key=lambda run: (run.median_seconds(), sum(run.times())))
    others = ", ".join(run.model for run in qualified if run is not best)
    return best.model, (
        f"Recommended daily model: **{best.model}**, the fastest of the models with at least {PASS_MARK} of "
        f"{len(QUESTIONS)} right and every computed question right (median model time {best.median_seconds():.1f} s)."
        + (f" Also qualified: {others}." if others else "")
    )


def build_report(runs: list[ModelRun], today: date, searches: list[str]) -> str:
    _, recommendation = recommend(runs)
    lines = [
        "# Answer quality - measured data",
        "",
        f"Run on {today:%d %B %Y}: {len(QUESTIONS)} questions, thinking off. Each search ran once and every model "
        "answered from the same results. Model time is the local model only; the shared search time is left out, "
        "and questions the code works out alone take no model time.",
        "",
        "## Results",
        "",
        "| Model | Right | Computed right | Current right | Median model time (s) | Worst (s) | Total (s) |",
        "|---|---|---|---|---|---|---|",
    ]
    for run in runs:
        if run.problem:
            lines.append(f"| {run.model} | could not run: {run.problem} | | | | | |")
            continue
        times = run.times()
        cells = [f"{right} of {asked}" for right, asked in (run.count(), run.count("computed"), run.count("current"))]
        lines.append(
            f"| {run.model} | {' | '.join(cells)} | {run.median_seconds():.1f} | "
            f"{max(times, default=0):.1f} | {sum(times):.1f} |"
        )
    lines += [
        "",
        recommendation,
        "",
        f"The default model is still `{settings.LLM_MODEL}` (LLM_MODEL in spike/settings.py). "
        "It changes only when you agree.",
        "",
        "## Every answer",
        "",
    ]
    for number, question in enumerate(QUESTIONS, start=1):
        lines += [f"**{number}. {question.text}** ({question.kind}). Expected: {_say_expected(expected(question, today))}", ""]
        for run in runs:
            for result in run.results:
                if result.question is question:
                    took = "worked out by code" if result.seconds is None else f"{result.seconds:.1f} s"
                    error = f", error: {result.error}" if result.error else ""
                    verdict = "right" if result.right else "WRONG"
                    lines.append(f"- {run.model}: {verdict} ({took}, {result.kind}{error}): \"{result.answer}\"")
        lines.append("")
    lines += ["## What left the PC", "", f"{len(searches)} search queries to html.duckduckgo.com, each once:", ""]
    lines += [f"- {query}" for query in searches] or ["- none"]
    lines += ["", "Plus a normal page request for the top 2 results of each. No audio, no answers, no page text.", ""]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask 30 questions with expected answers on local models.")
    parser.add_argument("--models", nargs="+", default=[settings.LLM_MODEL], help="Ollama models you have pulled")
    parser.add_argument("--no-confirm", action="store_true", help="do not ask before the searches")
    args = parser.parse_args()
    today = date.today()

    looked_up = sum(facts.direct(question.text, today) is None for question in QUESTIONS)
    print(f"{len(QUESTIONS)} questions on {', '.join(args.models)}, thinking off.")
    if not args.no_confirm:
        print(f"  This will leave your PC: up to {looked_up} search queries to DuckDuckGo, one per question that")
        print(f"  needs the web (each is printed as it is sent), then the top {settings.PAGES_TO_READ} result pages of each.")
        print("  Each search runs once and is shared by every model.")
        if not consent.confirm("  Run the searches?"):
            print("Nothing was sent.")
            return

    find = SharedSearch()
    runs = []
    for model in args.models:
        print(f"\n{model}")
        runs.append(run_model(model, find, today))
    OUT_FILE.write_text(build_report(runs, today, list(find.cache)), encoding="utf-8")

    print()
    for run in runs:
        if run.problem:
            print(f"{run.model}: could not run ({run.problem})")
            continue
        right, asked = run.count()
        computed_right, computed = run.count("computed")
        print(f"{run.model}: {right} of {asked} right, computed {computed_right} of {computed}, "
              f"median model time {run.median_seconds():.1f} s")
    print(recommend(runs)[1].replace("**", ""))
    print(f"The default model is still {settings.LLM_MODEL}; it changes only when you agree.")
    print(f"Every answer is in {OUT_FILE.name}.")


if __name__ == "__main__":
    main()
