from cachetools import TTLCache

search_cache = TTLCache(
    maxsize=100,
    ttl=300,
)