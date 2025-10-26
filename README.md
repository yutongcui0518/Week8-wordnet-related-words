# Week8-wordnet-related-words
Sense-focused related word explorer using NLTK WordNet. Given an English word, it selects the most relevant noun sense and prints up to 5 items for synonyms, hypernyms, hyponyms, and coordinate (sibling) terms.

1) Imports
import nltk
from nltk.corpus import wordnet as wn
from typing import Dict, List, Set, Optional


Brings in NLTK and its WordNet interface, plus type hints for readability.

2) Make sure WordNet is available
try:
    wn.ensure_loaded()
except LookupError:
    nltk.download('wordnet')
    nltk.download('omw-1.4')


Tries to load the WordNet corpus.

If it’s missing, downloads it (and omw-1.4, which provides extra lemma data).

This makes the script “just work” on first run.

3) Stop-word list
STOP = {"be", "is", "are", "am", "the", "a", "an", "of", "to", "in", "on", "for", "and", "or", "but"}


A small set of function words we never want to output.

Keeps results meaningful and avoids clutter.

4) Text normalization
def normalize(w: str) -> str:
    return (w or "").strip().lower().replace("_", " ")


Cleans strings so outputs look consistent: trims spaces, lowercases, and turns word_like_this into word like this.

5) Deduplicate + sort + cap
def uniq_sorted(words: Set[str], limit: int = 5) -> List[str]:
    return sorted(list(words), key=lambda x: (len(x), x))[:limit]


Takes a set of words, removes duplicates (already a set),

Sorts by length first, then alphabetically (more readable),

Keeps only the first 5 items (the assignment’s compact display).

6) Choose the “best” sense (synset)
def pick_best_synset(synsets: List[wn.synset]) -> Optional[wn.synset]:
    ...


WordNet often returns many senses for a word (e.g., school as a place vs. a shoal of fish).

This function scores each synset with a light heuristic and returns the highest-scoring one.

How scoring works:

A small keyword list per part-of-speech (POS) checks whether the definition contains domain words (e.g., education, institution). Matches are weighted heavily.

It also rewards synsets that have more structure (more hyponyms/hypernyms) and more lemmas—usually indicating common, useful senses.

Finally, it picks the synset with the highest score.

7) Collect related words for that single, focused sense
def get_related_words(word: str, per_group: int = 5, pos: str = 'n') -> Dict[str, List[str]]:
    """
    Return related words for a single, focused sense.
    Groups: synonyms, hypernyms, hyponyms, coordinates (sibling terms).
    """


Step-by-step:

Normalize the input word and set up an “empty” result shape.

Ask WordNet for synsets restricted to a POS (pos='n' → noun by default).

Use pick_best_synset to select one most relevant sense s. If none, return empty.

Build four sets (to avoid duplicates):

Synonyms: all lemmas in s.

Hypernyms: lemmas in s.hypernyms().

Hyponyms: lemmas in s.hyponyms().

Coordinates: for each hypernym of s, look at its hyponyms; collect lemmas from those sibling nodes (excluding s itself).

Filter out the original word and stop-words, normalize everything.

Convert each set with uniq_sorted(..., per_group) so each group prints at most 5 clean items.

Return a dictionary that also includes the chosen sense name and definition for transparency.

8) Pretty printing to the console
def pretty_print(center: str, groups: Dict[str, List[str]]):
    ...


Prints the center word.

If a sense was selected, prints Sense: <synset_name> — <definition> so the reader knows which meaning we expanded.

For each group (Synonyms, Hypernyms, Hyponyms, Coordinates), prints a numbered list or “(none)”.

9) The “main” block (script entry point)
if __name__ == "__main__":
    term = input("Enter an English word: ").strip() or "school"
    groups = get_related_words(term, per_group=5, pos='n')
    pretty_print(term, groups)


When you run the file directly, it:

Prompts for a word (defaults to school if you just press Enter),

Gets related words for the noun sense with 5 per group,

Prints the results.
