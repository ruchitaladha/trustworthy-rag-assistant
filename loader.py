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
