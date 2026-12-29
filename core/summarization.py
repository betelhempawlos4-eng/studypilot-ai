import re
from collections import Counter


STOP_WORDS = {
    "the", "a", "an", "and", "or", "but", "if", "then", "than",
    "is", "are", "was", "were", "be", "been", "being", "to",
    "of", "in", "on", "at", "by", "for", "from", "with", "as",
    "it", "its", "this", "that", "these", "those", "we", "they",
    "he", "she", "you", "i", "them", "their", "our", "your",
    "which", "who", "what", "when", "where", "why", "how",
    "can", "could", "may", "might", "will", "would", "should",
    "do", "does", "did", "has", "have", "had", "not", "no",
    "so", "such", "also", "very", "more", "most", "some",
    "many", "much", "into", "about", "after", "before",
    "between", "through", "during", "each", "other", "there"
}


def split_sentences(text):
    text = re.sub(r'\s+', ' ', text).strip()

    if not text:
        return []

    return [
        sentence.strip()
        for sentence in re.split(r'(?<=[.!?])\s+', text)
        if sentence.strip()
    ]


def get_words(sentence):
    words = re.findall(r'\b[a-zA-Z]{3,}\b', sentence.lower())
    return [word for word in words if word not in STOP_WORDS]


def format_points(sentences):
    return "\n".join(
        f"{index}. {sentence}"
        for index, sentence in enumerate(sentences, start=1)
    )


def summarize_text(text, ratio=0.35, max_sentences=8):
    if not text or not text.strip():
        return "There is no study material to summarize."

    sentences = split_sentences(text)

    if len(sentences) <= 3:
        return format_points(sentences)

    word_frequencies = Counter()

    for sentence in sentences:
        word_frequencies.update(set(get_words(sentence)))

    if not word_frequencies:
        return format_points(sentences[:max_sentences])

    highest_frequency = max(word_frequencies.values())

    for word in word_frequencies:
        word_frequencies[word] /= highest_frequency

    scored_sentences = []

    for index, sentence in enumerate(sentences):
        words = get_words(sentence)

        if not words:
            continue

        score = sum(word_frequencies[word] for word in words)
        score /= len(words) ** 0.5

        if index == 0:
            score *= 1.15

        if len(words) < 5:
            score *= 0.5

        scored_sentences.append((index, score, sentence))

    if not scored_sentences:
        return format_points(sentences[:max_sentences])

    target_count = max(1, round(len(sentences) * ratio))
    target_count = min(target_count, max_sentences, len(scored_sentences))

    selected = sorted(
        scored_sentences,
        key=lambda item: item[1],
        reverse=True
    )[:target_count]

    selected = sorted(selected, key=lambda item: item[0])

    selected_sentences = [item[2] for item in selected]

    return format_points(selected_sentences)


def extract_key_terms(text, limit=8):
    words = []

    for sentence in split_sentences(text):
        words.extend(get_words(sentence))

    frequencies = Counter(words)

    return [
        word.title()
        for word, count in frequencies.most_common(limit)
    ]
