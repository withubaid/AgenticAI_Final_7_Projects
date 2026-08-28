from ddgs import DDGS


def hunt_leads(
    category: str,
    location: str,
    max_results: int = 30,
    require_gmail: bool = False,
) -> list[dict]:

    queries = [
        f'"{category}" "{location}" contact email',
        f'"{category}" "{location}" contact',
        f'"{category}" "{location}" email',
        f'"{category}" "{location}" "gmail.com"',
    ]

    collected = []
    seen = set()

    try:
        with DDGS() as ddgs:

            for query in queries:

                try:
                    results = ddgs.text(
                        query,
                        region="wt-wt",
                        safesearch="moderate",
                        max_results=max_results,
                    )

                    for result in results or []:

                        url = (result.get("href") or "").strip()

                        key = url

                        if not key:
                            key = (
                                (result.get("title") or "").strip().lower()
                                + "|"
                                + (result.get("body") or "").strip().lower()[:100]
                            )

                        if key in seen:
                            continue

                        seen.add(key)
                        collected.append(result)

                        if len(collected) >= max_results:
                            return collected

                except Exception as e:
                    print(f"Search query failed: {query}")
                    print(e)
                    continue

        return collected

    except Exception as e:
        raise RuntimeError(f"Web search failed: {e}")