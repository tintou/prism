import json
import logging
import urllib.request
from functools import lru_cache

ENTITY_URL = "https://www.wikidata.org/wiki/Special:EntityData/{}.json"
WEBSITE_PROPERTY = "P856"


@lru_cache(maxsize=None)
def get_wikidata_info(qid):
    """Return (label, website) for a Wikidata entity. Missing values are None."""
    try:
        request = urllib.request.Request(
            ENTITY_URL.format(qid), headers={"User-Agent": "prism-gtfs"}
        )
        with urllib.request.urlopen(request, timeout=10) as response:
            entity = json.load(response)["entities"][qid]
    except (OSError, ValueError, KeyError) as error:
        logging.warning("Could not fetch Wikidata entity {}: {}".format(qid, error))
        return None, None

    labels = entity.get("labels", {})
    label = (labels.get("en") or next(iter(labels.values()), {})).get("value")

    website = None
    for claim in entity.get("claims", {}).get(WEBSITE_PROPERTY, []):
        website = claim.get("mainsnak", {}).get("datavalue", {}).get("value")
        if website:
            break
    return label, website
