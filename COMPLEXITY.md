# Algorithm Complexity

| Function | Time | Space | Reason |
|---|---|---|---|
| `binary_search` | O(log n) | O(1) | It halves the remaining search range each iteration. |
| `merge_sort` | O(n log n) | O(n) | It splits into halves and merges every item at each level. |
| `find_duplicates` | O(n) | O(n) | Each ID is checked in a set and duplicates are stored separately. |
| `top_k_heaviest` | O(n log n) | O(n) | It sorts every parcel by weight and then ID. |
| `shortest_route` | O((V + E) log V) | O(V) | Each vertex and edge is processed with a heap-based priority queue. |
