from typing import Iterable, List, TypeVar

T = TypeVar("T")


def chunked(iterable: Iterable[T], n: int) -> List[List[T]]:
    """
    Simple chunking helper. Returns a list of lists where each inner list has up to n items.
    """
    if n <= 0:
        raise ValueError("n must be > 0")
    items = list(iterable)
    return [items[i : i + n] for i in range(0, len(items), n)]

