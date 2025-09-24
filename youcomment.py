# copy of main
import time
import csv
import emoji
from googleapiclient.discovery import build
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import matplotlib.pyplot as plt

# Your API Key
API_KEY = "#"

# Initialize the YouTube API client
YOUTUBE_API_SERVICE_NAME = "youtube"
YOUTUBE_API_VERSION = "v3"

# Sentiment Analyzer
commentbot = SentimentIntensityAnalyzer()

# Timer and Results Counter
timer = 2
count = 0
fresult = {"positivenum": 0, "negativenum": 0, "neutralnum": 0}

# Define a dictionary for emojis and their sentiment
emoji_sentiment = {
    "🌹": "positive",
    "💐": "positive",
    "🎉": "positive",
    "❤": "positive",
    "😅": "positive",
    "🙏":"positive",
    # Add more emojis and their sentiments as needed
}

def get_authenticated_service():
    """Authenticate and create YouTube API client."""
    return build(YOUTUBE_API_SERVICE_NAME, YOUTUBE_API_VERSION, developerKey=API_KEY)

# Function to fetch comments
def get_comment_threads(youtube, video_id, comments=[], token=""):
    """Fetch top-level comments for a given video ID."""
    results = youtube.commentThreads().list(
        part="snippet",
        pageToken=token,
        videoId=video_id,
        textFormat="plainText"
    ).execute()

    for item in results["items"]:
        comment = item["snippet"]["topLevelComment"]
        text = comment["snippet"]["textDisplay"]
        comments.append(text)

    if "nextPageToken" in results:
        return get_comment_threads(youtube, video_id, comments, results["nextPageToken"])
    else:
        return comments

def convert_emojis_to_text(comment):
    """Convert emojis in the comment to descriptive text."""
    return emoji.demojize(comment)

# Function to check emoji sentiment
def check_emoji_sentiment(comment):
    """Check for emojis in the comment and return sentiment count."""
    positive_count = 0
    negative_count = 0
    neutral_count = 0

    for emoji_char, sentiment in emoji_sentiment.items():
        if emoji_char in comment:
            if sentiment == "positive":
                positive_count += 1
            elif sentiment == "negative":
                negative_count += 1
            elif sentiment == "neutral":
                neutral_count += 1

    return positive_count, negative_count, neutral_count

if __name__ == "__main__":
    video_id = input("Enter the YouTube video ID: ")  # Prompt for video ID
    if not video_id:
        exit("Error: Video ID is required.")

    youtube = get_authenticated_service()
    try:
        # Fetch comments
        video_comment_threads = get_comment_threads(youtube, video_id)
        with open('commentscraperfile.csv', 'w', newline='', encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
            for comment in video_comment_threads:
                writer.writerow([comment])

        print(f"\n==> Scraped {len(video_comment_threads)} comments to commentscraperfile.csv\n")

        # Sentiment Analysis
        with open("commentscraperfile.csv", "r", encoding="utf-8", errors='ignore') as csvfile:
            for line in csvfile:
                line = line.strip()
                if not line:
                    continue  # Skip empty lines

                # Convert emojis to text
                line_with_text_emojis = convert_emojis_to_text(line)

                # Perform sentiment analysis with VADER
                vs = commentbot.polarity_scores(line_with_text_emojis)

                # Check for emoji sentiment
                positive_emoji_count, negative_emoji_count, neutral_emoji_count = check_emoji_sentiment(line)

                # Combine results
                count += 1
                if vs['compound'] >= 0.05 or positive_emoji_count > 0:
                    fresult["positivenum"] += 1
                elif vs['compound'] <= -0.05 or negative_emoji_count > 0:
                    fresult["negativenum"] += 1
                else:
                    fresult["neutralnum"] += 1

        # Generate Report
        positivenum = fresult["positivenum"]
        negativenum = fresult["negativenum"]
        neutralnum = fresult["neutralnum"]

        positive_percentage = (positivenum / count) * 100
        negative_percentage = (negativenum / count) * 100
        neutral_percentage = (neutralnum / count) * 100

        print(f"==> Positive Comments: {positivenum} ({positive_percentage:.2f}%)")
        print(f"==> Negative Comments: {negativenum} ({negative_percentage:.2f}%)")
        print(f"==> Neutral Comments: {neutralnum} ({neutral_percentage:.2f}%)")

        # Visualization
        labels = ['Positive', 'Negative', 'Neutral']
        sizes = [positive_percentage, negative_percentage, neutral_percentage]
        colors = ['green', 'red', 'gold']
        explode = (0.01, 0.01, 0.01)

        plt.pie(sizes, explode=explode, labels=labels, colors=colors,
                autopct='%1.1f%%', startangle=120, textprops={'fontsize': 10})
        plt.axis('equal')
        plt.tight_layout()
        plt.show()

    except Exception as e:
        print(f"An error occurred: {e}")
