def normalize_abstract(abstract):
    if isinstance(abstract, dict):  # OpenAlex inverted index
        pairs = []
        for word, positions in abstract.items():
            for pos in positions:
                pairs.append((pos, word))
        pairs.sort(key=lambda x: x[0])
        return " ".join([w for _, w in pairs])

    if abstract is None:
        return ""

    return str(abstract)