from pathlib import Path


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


if __name__ == "__main__":
    policy_directory = Path("data/policies")

    for policy_path in sorted(policy_directory.glob("*.md")):
        metadata, body = load_policy(policy_path)

        print(f"\n=== {policy_path.name} ===")
        print(metadata)
        print(body[:300])
