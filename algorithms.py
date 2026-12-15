"""Core algorithms used by the Vaigai Parcel Service."""

import heapq


# AI-assisted (Codex), checked by me
def binary_search(sorted_items, target):
    """Return the index of target in a sorted list, or -1."""
    low = 0
    high = len(sorted_items) - 1
    while low <= high:
        middle = (low + high) // 2
        if sorted_items[middle] == target:
            return middle
        if sorted_items[middle] < target:
            low = middle + 1
        else:
            high = middle - 1
    return -1


# AI-assisted (Codex), checked by me
def merge_sort(items, key=None):
    """Return a stable ascending list, using key when supplied."""
    if len(items) <= 1:
        return list(items)

    middle = len(items) // 2
    left = merge_sort(items[:middle], key)
    right = merge_sort(items[middle:], key)
    result = []
    left_index = 0
    right_index = 0

    while left_index < len(left) and right_index < len(right):
        left_value = key(left[left_index]) if key is not None else left[left_index]
        right_value = key(right[right_index]) if key is not None else right[right_index]
        if left_value <= right_value:
            result.append(left[left_index])
            left_index += 1
        else:
            result.append(right[right_index])
            right_index += 1

    result.extend(left[left_index:])
    result.extend(right[right_index:])
    return result


# AI-assisted (Codex), checked by me
def find_duplicates(ids):
    """Return duplicate IDs once each, in alphabetical order."""
    seen = set()
    duplicates = set()
    for item_id in ids:
        if item_id in seen:
            duplicates.add(item_id)
        else:
            seen.add(item_id)
    return sorted(duplicates)


# AI-assisted (Codex), checked by me
def top_k_heaviest(parcels, k):
    """Return the IDs of the k heaviest parcels."""
    if k <= 0:
        return []
    ordered = sorted(parcels, key=lambda item: (-item[1], item[0]))
    return [parcel_id for parcel_id, _ in ordered[:k]]


# AI-assisted (Codex), checked by me
def build_graph(rows):
    """Build an undirected adjacency dictionary from road rows."""
    graph = {}
    for town_a, town_b, km in rows:
        graph.setdefault(town_a, {})[town_b] = km
        graph.setdefault(town_b, {})[town_a] = km
    return graph


# AI-assisted (Codex), checked by me
def shortest_route(graph, start, end):
    """Return the shortest distance and town path using Dijkstra."""
    if start not in graph:
        raise ValueError(f"Unknown town: {start}")
    if end not in graph:
        raise ValueError(f"Unknown town: {end}")
    if start == end:
        return 0, [start]

    queue = [(0, start, (start,))]
    distances = {start: 0}
    while queue:
        distance, town, path = heapq.heappop(queue)
        if distance != distances.get(town):
            continue
        if town == end:
            return distance, list(path)
        for neighbour, km in graph[town].items():
            candidate = distance + km
            if candidate < distances.get(neighbour, float("inf")):
                distances[neighbour] = candidate
                heapq.heappush(queue, (candidate, neighbour, path + (neighbour,)))
    return None, []
