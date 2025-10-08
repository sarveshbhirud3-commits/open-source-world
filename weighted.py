from typing import Dict, List, Tuple
import heapq

class TrieNode:
    def __init__(self):
        self.children: Dict[str, TrieNode] = {}
        self.is_word = False
        self.freq = 0  # frequency if word ends here
        self.topk: List[Tuple[int,str]] = []  # min-heap of (-freq, word) for top-k at node

class AutocompleteTrie:
    def __init__(self, k=5):
        self.root = TrieNode()
        self.k = k

    def insert(self, word: str, freq: int=1):
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
            # maintain top-k at this node
            heapq.heappush(node.topk, (-freq, word))
            # remove duplicates: keep at most k unique words in some implementations you'd use dict; keep simpler here:
            # Trim to >k by popping worst
            if len(node.topk) > self.k * 3:  # allow some buffer then rebuild unique
                # rebuild unique topk
                tmp = {}
                while node.topk:
                    f,w = heapq.heappop(node.topk)
                    if w not in tmp or tmp[w] < f:
                        tmp[w] = f
                node.topk = [ (f,w) for w,f in tmp.items() ]
                heapq.heapify(node.topk)
                while len(node.topk) > self.k:
                    heapq.heappop(node.topk)

        node.is_word = True
        node.freq = freq

    def suggest(self, prefix: str, k=None) -> List[Tuple[str,int]]:
        if k is None: k = self.k
        node = self.root
        for ch in prefix:
            if ch not in node.children:
                return []
            node = node.children[ch]
        # extract from node.topk (they are negative freqs)
        cand = sorted(set(node.topk), key=lambda x: (x[0], x[1]))[:k]
        return [(w, -f) for f,w in cand]

# Example
if __name__ == "__main__":
    words = [("apple", 10), ("app", 15), ("application", 4), ("ape", 5), ("apex", 3), ("banana", 9)]
    t = AutocompleteTrie(k=3)
    for w,f in words:
        t.insert(w,f)
    print(t.suggest("ap"))  # top suggestions starting with ap
