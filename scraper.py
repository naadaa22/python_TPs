import requests
from bs4 import BeautifulSoup
import matplotlib.pyplot as plt


def main():
    # URL for Hacker News "Who is hiring?" - February 2025
    url = "https://news.ycombinator.com/item?id=42919502"

    print(f"Scraping: {url}")

    # Make HTTP request
    response = requests.get(url)
    print(f"Response Status: {response.status_code}")

    # Parse HTML content
    soup = BeautifulSoup(response.content, "html.parser")

    # Find elements with class="ind" and indent level 0 (top-level comments)
    elements = soup.find_all(class_="ind", indent=0)

    # For each element, find the next element with class="comment"
    comments = [e.find_next(class_="comment") for e in elements]

    print(f"Total job posts found: {len(comments)}")

    # Map of technologies to track
    keywords = {
        "python": 0,
        "javascript": 0,
        "typescript": 0,
        "go": 0,
        "c#": 0,
        "java": 0,
        "rust": 0,
        "ruby": 0,
        "swift": 0,
        "kotlin": 0,
        "php": 0,
        "c++": 0
    }

    # Process each comment
    for comment in comments:
        # Get text and convert to lowercase
        comment_text = comment.get_text().lower()

        # Split into words and clean punctuation
        words = comment_text.split(" ")
        words = {w.strip(".,/:;!@#$%^&*()[]{}<>?\"'") for w in words}

        # Count keyword occurrences (once per post)
        for k in keywords:
            if k in words:
                keywords[k] += 1

    # Display results
    print("\n" + "=" * 50)
    print("TECHNOLOGY POPULARITY RESULTS")
    print("=" * 50)

    # Sort by popularity
    sorted_keywords = dict(sorted(keywords.items(), key=lambda x: x[1], reverse=True))

    for tech, count in sorted_keywords.items():
        if count > 0:
            print(f"{tech:12} : {count} mention(s)")

    # Create visualization
    # Filter out technologies with zero mentions
    techs = [k for k in keywords.keys() if keywords[k] > 0]
    counts = [keywords[k] for k in techs]

    if techs:
        plt.figure(figsize=(12, 6))
        bars = plt.bar(techs, counts, color='skyblue', edgecolor='navy')

        # Customize the chart
        plt.xlabel("Programming Languages / Technologies", fontsize=12)
        plt.ylabel("Number of Mentions", fontsize=12)
        plt.title("Hacker News Job Postings - Technology Popularity (Feb 2025)", fontsize=14)

        # Add value labels on top of bars
        for bar, count in zip(bars, counts):
            plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                     str(count), ha='center', va='bottom', fontsize=10)

        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.show()
    else:
        print("\nNo technology mentions found!")


if __name__ == "__main__":
    main()