from pathlib import Path
import json
import re

def load_policy(path):
    """Load a Markdown policy and return its front-matter metadata and body."""
    text = Path(path).read_text(encoding="utf-8")

    if not text.startswith("---"):
        return {}, text.strip()

    _, front_matter, body = text.split("---", 2)

    metadata = {}
    for line in front_matter.strip().splitlines():
        if ":" not in line:
            continue

        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip()

    return metadata, body.strip()


def filter_policies(directory, keyword=None, metadata_field=None, metadata_value=None):
    """Return policies matching a keyword or a metadata field/value pair."""
    matches = []

    for policy_path in sorted(Path(directory).glob("*.md")):
        metadata, body = load_policy(policy_path)
        keyword_match = keyword is not None and (
            keyword.lower() in body.lower()
            or any(keyword.lower() in str(value).lower() for value in metadata.values())
        )
        metadata_match = (
            metadata_field is not None
            and metadata_value is not None
            and str(metadata.get(metadata_field, "")).lower()
            == str(metadata_value).lower()
        )

        if keyword_match or metadata_match:
            matches.append((policy_path, metadata, body))

    return matches


def get_visible_current_policies(directory, user_access_levels):
    """Return current policies visible to the user's access levels."""
    if isinstance(user_access_levels, str):
        user_access_levels = {user_access_levels.lower()}
    else:
        user_access_levels = {str(level).lower() for level in user_access_levels}

    matches = []
    for policy_path in sorted(Path(directory).glob("*.md")):
        metadata, body = load_policy(policy_path)
        access_level = metadata.get("access_level", "").lower()

        if (
            metadata.get("status", "").lower() == "current"
            and (access_level == "all_employees" or access_level in user_access_levels)
        ):
            matches.append((policy_path, metadata, body))

    return matches


def chunk_policy(policy, max_chars=600):
    """Split a (path, metadata, body) policy into metadata-bearing chunks."""
    if max_chars < 1:
        raise ValueError("max_chars must be at least 1")

    source_path, metadata, body = policy
    text_chunks = []
    current_chunk = ""

    def save_chunk():
        nonlocal current_chunk
        if current_chunk:
            text_chunks.append(current_chunk)
            current_chunk = ""

    for paragraph in body.strip().split("\n\n"):
        paragraph = paragraph.strip()
        if not paragraph:
            continue

        separator = "\n\n" if current_chunk else ""
        if len(current_chunk) + len(separator) + len(paragraph) <= max_chars:
            current_chunk += separator + paragraph
            continue

        save_chunk()
        words = paragraph.split()
        paragraph_chunk = ""
        for word in words:
            if len(word) > max_chars:
                if paragraph_chunk:
                    text_chunks.append(paragraph_chunk)
                    paragraph_chunk = ""
                text_chunks.extend(
                    word[index:index + max_chars]
                    for index in range(0, len(word), max_chars)
                )
                continue

            separator = " " if paragraph_chunk else ""
            if len(paragraph_chunk) + len(separator) + len(word) > max_chars:
                text_chunks.append(paragraph_chunk)
                paragraph_chunk = word
            else:
                paragraph_chunk += separator + word

        if paragraph_chunk:
            current_chunk = paragraph_chunk

    save_chunk()

    return [
        {
            "text": text,
            "title": metadata.get("title", ""),
            "version": metadata.get("version", ""),
            "access_level": metadata.get("access_level", ""),
            "source_path": str(source_path),
        }
        for text in text_chunks
    ]


def search_chunks(chunks, query, top_k=3):
    """Rank whole-word query matches, counting title matches twice."""
    query_words = set(re.findall(r"\w+", query.casefold()))
    results = []

    for chunk in chunks:
        text_words = set(re.findall(r"\w+", chunk["text"].casefold()))
        title_words = set(re.findall(r"\w+", chunk["title"].casefold()))
        score = sum(
            2 if word in title_words else 1
            for word in query_words
            if word in title_words or word in text_words
        )
        if score > 0:
            results.append({
                "text": chunk["text"],
                "title": chunk["title"],
                "version": chunk["version"],
                "access_level": chunk["access_level"],
                "source_path": chunk["source_path"],
                "score": score,
            })

    return sorted(results, key=lambda result: result["score"], reverse=True)[:top_k]


def has_enough_evidence(results, minimum_score=2):
    """Return whether any result reaches the minimum evidence score."""
    return bool(results) and max(result["score"] for result in results) >= minimum_score


def answer_question(chunks, query):
    """Answer from the top matching chunk, or decline when evidence is weak."""
    stop_words = {
        "a", "an", "and", "can", "do", "for", "how", "i", "in", "is",
        "it", "me", "my", "of", "on", "or", "the", "to", "what", "when",
        "where", "who", "why", "with",
    }
    search_query = " ".join(
        word for word in re.findall(r"\w+", query.casefold())
        if word not in stop_words
    )
    results = search_chunks(chunks, search_query)
    if not has_enough_evidence(results):
        return "I don't have enough evidence to answer that"

    top_result = results[0]
    citation = (
        f"Source: {top_result['title']}, version {top_result['version']}, "
        f"{top_result['source_path']}"
    )
    return f"{top_result['text']}\n\n{citation}"


if __name__ == "__main__":
    policy_directory = Path("data/policies")

    audiences = {
        "All employees": {"all_employees"},
        "Managers only": {"managers_only"},
    }

    for audience, access_levels in audiences.items():
        policies = get_visible_current_policies(policy_directory, access_levels)
        titles = [metadata.get("title", "Untitled") for _, metadata, _ in policies]

        print(f"{audience}: {len(titles)} policies")
        for title in titles:
            print(f"- {title}")

    employee_policies = get_visible_current_policies(
        policy_directory, {"all_employees"}
    )
    chunks = [
        chunk
        for policy in employee_policies
        for chunk in chunk_policy(policy)
    ]
    print(f"\nAll employee policy chunks: {len(chunks)}")
    questions = (
        "How many days can I work remote?",
        "Can I bring my pet to the office?",
    )
    for query in questions:
        print(f"\nQuestion: {query}")
        print(answer_question(chunks, query))
