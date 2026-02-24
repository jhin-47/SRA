TOP_VENUES = {
    # ML / AI
    "neurips", "nips", "icml", "iclr", "aaai", "ijcai",
    # CV
    "cvpr", "iccv", "eccv",
    # NLP
    "acl", "emnlp", "naacl",
    # Robotics
    "icra", "iros", "rss",
    # HCI (멀티모달/설명가능성 연관)
    "chi", "uist", "ubicomp",
}

def is_top_venue(venues):
    if not venues:
        return False

    for v in venues:
        v_norm = v.lower()
        for key in TOP_VENUES:
            if key in v_norm:
                return True
    return False