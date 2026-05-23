from flask import Flask, render_template, request
import pandas as pd
from textblob import TextBlob

app = Flask(__name__)

# -----------------------------------
# LOAD DATASET
# -----------------------------------

df = pd.read_csv("tweets.csv")


# -----------------------------------
# BOT SCORE FUNCTION
# -----------------------------------

def calculate_bot_score(username, followers, following):

    score = 0

    if followers < 50:
        score += 30

    if following > followers * 3:
        score += 30

    if any(char.isdigit() for char in username):
        score += 20

    if len(username) > 12:
        score += 20

    return min(score, 100)


# -----------------------------------
# HOME ROUTE
# -----------------------------------

@app.route("/", methods=["GET", "POST"])
def index():

    tweets_data = []
    keyword = ""

    if request.method == "POST":

        keyword = request.form["keyword"]

        filtered_df = df[
            df["tweet"].str.contains(
                keyword,
                case=False,
                na=False
            )
        ]

        for _, row in filtered_df.iterrows():

            text = row["tweet"]

            polarity = TextBlob(text).sentiment.polarity

            if polarity > 0:
                sentiment = "Positive"

            elif polarity < 0:
                sentiment = "Negative"

            else:
                sentiment = "Neutral"

            bot_score = calculate_bot_score(
                row["username"],
                row["followers"],
                row["following"]
            )

            tweets_data.append({
                "username": row["username"],
                "tweet": text,
                "followers": row["followers"],
                "sentiment": sentiment,
                "bot_score": bot_score
            })

    return render_template(
        "index.html",
        tweets=tweets_data,
        keyword=keyword
    )


# -----------------------------------
# MAIN
# -----------------------------------

if __name__ == "__main__":
    app.run(debug=True)