def active(rows):
    return [r for r in rows if not r.archived]

def visible(rows):
    return sorted(active(rows), key=lambda r: (-r.priority, r.created))
