"""Every setting the spike has, in one place.

Change a value here, or set the environment variable named next to it
(for example in PowerShell:  $env:SPIKE_STT_MODEL = "small.en").
"""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT / "models"
LOGS_DIR = ROOT / "logs"

# M1 speak
TTS_BACKEND = os.environ.get("SPIKE_TTS_BACKEND", "piper")  # "piper" or "windows"
PIPER_VOICE = os.environ.get("SPIKE_PIPER_VOICE", "en_US-lessac-medium")

# M2 listen
STT_MODEL = os.environ.get("SPIKE_STT_MODEL", "base.en")  # try "small.en" if fewer than 8 of 10 phrases are right
STT_BEAM_SIZE = int(os.environ.get("SPIKE_STT_BEAM_SIZE", "5"))  # 1 is faster, 5 is a little more accurate
SAMPLE_RATE = 16_000  # Whisper expects 16 kHz mono

# M3 research
OLLAMA_HOST = "http://127.0.0.1:11434"  # this PC only; research.py refuses anything else (D5)
LLM_MODEL = os.environ.get("SPIKE_LLM_MODEL", "llama3.2:3b")  # change only after the T3 quality run is agreed
LLM_THINKING = False  # thinking off (qwen3 and others): faster, and the answers are short
SEARCH_RESULTS = 8  # fetched, then ranked (T3); the best RESULTS_FOR_MODEL go to the model
RESULTS_FOR_MODEL = 5
PAGES_TO_READ = 2
PAGE_CHARS = int(os.environ.get("SPIKE_PAGE_CHARS", "3000"))  # fewer characters = faster model, less evidence

# T3 "tell me more" and "why?" read this much of each of the top 2 pages (kept in memory, not fetched again)
FOLLOWUP_PAGE_CHARS = int(os.environ.get("SPIKE_FOLLOWUP_PAGE_CHARS", "4000"))

# T3 source ranking (spike/ranking.py). A site matches when the host is the entry or ends in "." + entry,
# so "gov.in" covers pmindia.gov.in and "wikipedia.org" covers en.wikipedia.org.
RECENT_DAYS = 365  # for current questions, pages dated within this many days go up and older ones go down
OFFICIAL_SITES = (
    "gov", "gov.in", "nic.in", "gov.uk", "gov.au", "gc.ca", "europa.eu", "int",
    "edu", "edu.in", "ac.in", "ac.uk",
)
REFERENCE_SITES = ("wikipedia.org", "britannica.com")
NEWS_SITES = (
    "reuters.com", "apnews.com", "bbc.com", "bbc.co.uk", "theguardian.com", "nytimes.com",
    "washingtonpost.com", "wsj.com", "bloomberg.com", "ft.com", "economist.com", "npr.org",
    "aljazeera.com", "cnn.com", "cnbc.com", "abcnews.go.com", "cbsnews.com", "nbcnews.com",
    "thehindu.com", "indianexpress.com", "hindustantimes.com", "timesofindia.indiatimes.com",
    "economictimes.indiatimes.com", "ndtv.com", "livemint.com", "business-standard.com",
    "deccanherald.com", "news18.com", "espn.com", "espncricinfo.com",
)
LOW_QUALITY_SITES = (  # forums, question sites and content farms: pushed to the bottom
    "reddit.com", "quora.com", "answers.com", "answers.yahoo.com", "ask.com", "reference.com",
    "ehow.com", "brainly.com", "brainly.in", "chegg.com", "coursehero.com", "scribd.com",
    "pinterest.com", "facebook.com", "instagram.com", "x.com", "twitter.com", "tiktok.com",
    "youtube.com",
)
LOW_QUALITY_HOST_STARTS = ("forum.", "forums.", "community.", "answers.")
LOW_QUALITY_PATHS = ("/forum", "/forums/", "/threads/", "/community/", "/questions/")
