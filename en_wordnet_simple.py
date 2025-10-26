# en_wordnet_simple.py — WordNet related words (sense-focused, no scores)
import nltk
from nltk.corpus import wordnet as wn
from typing import Dict, List, Set, Optional

# Ensure WordNet is available; download on first run
try:
    wn.ensure_loaded()
except LookupError:
    nltk.download('wordnet')
    nltk.download('omw-1.4')

STOP = {"be", "is", "are", "am", "the", "a", "an", "of", "to", "in", "on", "for", "and", "or", "but"}

def normalize(w: str) -> str:
    return (w or "").strip().lower().replace("_", " ")

def uniq_sorted(words: Set[str], limit: int = 5) -> List[str]:
    # Deduplicate and sort for readability: by length, then alphabetically
    return sorted(list(words), key=lambda x: (len(x), x))[:limit]

def pick_best_synset(synsets: List[wn.synset]) -> Optional[wn.synset]:
    """Heuristic: prefer senses whose definition matches domain keywords and that have rich structure."""
    if not synsets:
        return None
    keywords = {
        'n': ['education', 'educational', 'institution', 'student', 'teacher', 'learning', 'class', 'school', 'college', 'university'],
        'v': ['teach', 'train', 'educate', 'discipline', 'polish'],
        'a': ['educational', 'academic']
    }
    def score(s):
        d = s.definition().lower()
        sc = sum(k in d for k in keywords.get(s.pos(), [])) * 5
        sc += len(s.hyponyms()) * 2 + len(s.hypernyms())
        sc += len(s.lemmas())
        return sc
    return max(synsets, key=score)

def get_related_words(word: str, per_group: int = 5, pos: str = 'n') -> Dict[str, List[str]]:
    """
    Return related words for a single, focused sense.
    Groups: synonyms, hypernyms, hyponyms, coordinates (sibling terms).
    """
    w = normalize(word)
    empty = {"sense": "", "definition": "", "synonyms": [], "hypernyms": [], "hyponyms": [], "coordinates": []}
    if not w or w in STOP:
        return empty

    synsets = wn.synsets(w, pos=pos)
    s = pick_best_synset(synsets)
    if not s:
        return empty

    syns: Set[str] = set()
    hypers: Set[str] = set()
    hypos: Set[str] = set()
    coords: Set[str] = set()

    for lemma in s.lemmas():
        t = normalize(lemma.name())
        if t and t != w and t not in STOP:
            syns.add(t)

    for h in s.hypernyms():
        for lemma in h.lemmas():
            t = normalize(lemma.name())
            if t and t != w and t not in STOP:
                hypers.add(t)

    for h in s.hyponyms():
        for lemma in h.lemmas():
            t = normalize(lemma.name())
            if t and t != w and t not in STOP:
                hypos.add(t)

    for h in s.hypernyms():
        for sib in h.hyponyms():
            if sib == s:
                continue
            for lemma in sib.lemmas():
                t = normalize(lemma.name())
                if t and t != w and t not in STOP:
                    coords.add(t)

    return {
        "sense": s.name(),
        "definition": s.definition(),
        "synonyms":  uniq_sorted(syns,   per_group),
        "hypernyms": uniq_sorted(hypers, per_group),
        "hyponyms":  uniq_sorted(hypos,  per_group),
        "coordinates": uniq_sorted(coords, per_group),
    }

def pretty_print(center: str, groups: Dict[str, List[str]]):
    print(f"\n[Center] {center}\n")
    if groups.get("sense"):
        print(f"Sense: {groups['sense']} — {groups['definition']}\n")

    for title in ("synonyms", "hypernyms", "hyponyms", "coordinates"):
        items = groups.get(title, [])
        print(f"{title.capitalize()}:")
        if items:
            for i, w in enumerate(items, 1):
                print(f"  {i:>2}. {w}")
        else:
            print("  (none)")
        print()

if __name__ == "__main__":
    term = input("Enter an English word: ").strip() or "school"
    groups = get_related_words(term, per_group=5, pos='n')
    pretty_print(term, groups)

