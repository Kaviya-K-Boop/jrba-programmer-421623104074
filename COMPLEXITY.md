# Time and Space Complexity Analysis

| Function | Time Complexity | Space Complexity | Reason |
| :--- | :--- | :--- | :--- |
| `binary_search(sorted_items, target)` | $O(\log n)$ | $O(1)$ | Halves the search range on every comparison while using only constant index variables (`low`, `mid`, `high`). |
| `merge_sort(items, key=None)` | $O(n \log n)$ | $O(n)$ | Splits the list into $\log n$ levels and merges all $n$ elements per level using auxiliary lists of size $O(n)$. |
| `find_duplicates(ids)` | $O(n + d \log d)$ (or $O(n)$ average when $d \ll n$) | $O(n)$ | Scans all $n$ IDs once using hash sets ($O(1)$ average lookup) and sorts the $d$ unique duplicates with merge sort. |
| `top_k_heaviest(parcels, k)` | $O(n \log n)$ | $O(n)$ | Sorts all $n$ parcels by weight and ID using `merge_sort` ($O(n \log n)$ time, $O(n)$ space) and slices the first $k$ items. |
| `shortest_route(graph, start, end)` | $O((V + E) \log V)$ | $O(V)$ | Uses Dijkstra's algorithm with a binary min-heap (`heapq`), relaxing each edge once and storing distances and predecessors for $V$ towns. |