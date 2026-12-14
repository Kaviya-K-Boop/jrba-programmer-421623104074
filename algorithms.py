import heapq


def binary_search(sorted_items, target):
    """Return the index of target in a sorted list without repeats, or -1 if not found."""
    low = 0
    high = len(sorted_items) - 1
    while low <= high:
        mid = (low + high) // 2
        if sorted_items[mid] == target:
            return mid
        elif sorted_items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


# AI-assisted (Gemini), checked by me
def merge_sort(items, key=None):
    """Return a new list sorted ascending by key(item) while preserving stability."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key=key)
    right = merge_sort(items[mid:], key=key)
    return _merge(left, right, key=key)


def _merge(left, right, key=None):
    """Merge two sorted lists stably."""
    result = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        left_val = key(left[i]) if key else left[i]
        right_val = key(right[j]) if key else right[j]
        if left_val <= right_val:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def find_duplicates(ids):
    """Return sorted list of duplicate ids in O(n) average time."""
    seen = set()
    duplicates = set()
    for item in ids:
        if item in seen:
            duplicates.add(item)
        else:
            seen.add(item)
    return merge_sort(list(duplicates))


def top_k_heaviest(parcels, k):
    """Return up to k parcel_ids with highest weight_kg; ties broken by smaller parcel_id."""
    if k <= 0 or not parcels:
        return []
    sorted_parcels = merge_sort(parcels, key=lambda p: (-p[1], p[0]))
    return [p[0] for p in sorted_parcels[:k]]


def build_graph(rows):
    """Build an undirected weighted adjacency dict from (town_a, town_b, km) rows."""
    graph = {}
    for town_a, town_b, km in rows:
        dist = int(km)
        graph.setdefault(town_a, {})[town_b] = dist
        graph.setdefault(town_b, {})[town_a] = dist
    return graph


# AI-assisted (Gemini), checked by me
def shortest_route(graph, start, end):
    """Find shortest (total_km, path_list) between start and end using Dijkstra's algorithm."""
    if start not in graph:
        raise ValueError(f"Unknown town: {start}")
    if end not in graph:
        raise ValueError(f"Unknown town: {end}")
    if start == end:
        return (0, [start])

    distances = {town: float("inf") for town in graph}
    previous = {town: None for town in graph}
    distances[start] = 0
    pq = [(0, start)]

    while pq:
        curr_dist, curr_town = heapq.heappop(pq)
        if curr_dist > distances[curr_town]:
            continue
        if curr_town == end:
            break
        for neighbor, weight in graph[curr_town].items():
            new_dist = curr_dist + weight
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                previous[neighbor] = curr_town
                heapq.heappush(pq, (new_dist, neighbor))

    if distances[end] == float("inf"):
        return (None, [])

    path = []
    curr = end
    while curr is not None:
        path.append(curr)
        curr = previous[curr]
    path.reverse()
    return (distances[end], path)