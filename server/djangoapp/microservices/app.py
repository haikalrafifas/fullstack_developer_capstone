"""Flask microservice exposing NLTK VADER sentiment analysis."""

import json
import os
from urllib.parse import unquote

import nltk
from flask import Flask
from nltk.sentiment import SentimentIntensityAnalyzer

# The course repository bundles the VADER lexicon for offline use.
NLTK_DATA_DIR = os.path.dirname(os.path.abspath(__file__))
if NLTK_DATA_DIR not in nltk.data.path:
    nltk.data.path.append(NLTK_DATA_DIR)

app = Flask("Sentiment Analyzer")
sia = SentimentIntensityAnalyzer()


@app.get("/")
def home():
    return (
        "Welcome to the Sentiment Analyzer. Use /analyze/<text> to get the sentiment."
    )


@app.get("/analyze/<path:input_txt>")
def analyze_sentiment(input_txt):
    text = unquote(input_txt).replace("+", " ")
    scores = sia.polarity_scores(text)
    pos = float(scores["pos"])
    neg = float(scores["neg"])
    neu = float(scores["neu"])
    if neg > pos and neg > neu:
        sentiment = "negative"
    elif neu > neg and neu > pos:
        sentiment = "neutral"
    else:
        sentiment = "positive"
    return app.response_class(
        response=json.dumps({"sentiment": sentiment}),
        status=200,
        mimetype="application/json",
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5050")))
