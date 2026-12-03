from pathlib import Path

from wordcount import word_frequency

HERE = Path(__file__).parent   # the folder this .py file is in


def top_words(filename, n=10):
    """Return the n most common words in a file as (word, count) pairs."""
    with open(HERE / filename, encoding="utf-8") as f:
        text = f.read()

    counts = word_frequency(text)
    sorted_counts = sorted(counts.items(), key=lambda pair: pair[1], reverse=True)
    return sorted_counts[:n]



if __name__ == "__main__":
    try:
        for word, count in top_words("sample.txt"):
            print(f"{word}: {count}")
    except FileNotFoundError:
        print("Could not find sample.txt. Check the file name and folder.")