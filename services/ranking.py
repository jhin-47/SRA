def filter_and_sort_papers(papers, mode="latest", year_from=None, year_to=None):
    # 1) 연도 필터
    if year_from is not None or year_to is not None:
        filtered = []
        for p in papers:
            y = p.get("year")
            if not y:
                continue
            if year_from is not None and y < year_from:
                continue
            if year_to is not None and y > year_to:
                continue
            filtered.append(p)
        papers = filtered

    # 2) 정렬
    if mode == "latest":
        return sorted(papers, key=lambda x: x.get("year") or 0, reverse=True)
    elif mode == "citations":
        return sorted(papers, key=lambda x: x.get("citations") or 0, reverse=True)
    return papers