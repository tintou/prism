import logging

from prism.misc.models import Agency
from prism.output.gtfs.builders.wikidata import get_wikidata_info


def build_agencies(osm_lines, config):
    use_network_as_agency = config["use_network_as_agency"]
    default_agency = config["default_agency_to_use"]

    tag_for_agency_name = "operator"
    alt_tag_tag_for_agency_name = "network"

    if use_network_as_agency:
        tag_for_agency_name = "network"
        alt_tag_tag_for_agency_name = "operator"

    agencies = {}
    wikidata_ids = {}

    for osm_line in osm_lines:
        agency_key = get_agency_key(osm_line, tag_for_agency_name)
        if not agency_key:
            logging.warning(
                "OSM QA : Missing {} on OSM line {}".format(
                    tag_for_agency_name, osm_line.id
                )
            )
            agencies["default_agency"] = default_agency
            continue

        if not agency_key in agencies:
            agencies[agency_key] = Agency(
                agency_key,
                None,
                osm_line.tags.get(tag_for_agency_name) or None,
                default_agency.agency_timezone,
                default_agency.agency_lang,
            )
        wikidata_id = osm_line.tags.get("{}:wikidata".format(tag_for_agency_name))
        if wikidata_id:
            wikidata_ids.setdefault(agency_key, wikidata_id)
        website = osm_line.tags.get(
            "{}:website".format(tag_for_agency_name)
        ) or osm_line.tags.get("{}:website".format(alt_tag_tag_for_agency_name))
        if website:
            agencies[agency_key] = agencies[agency_key]._replace(agency_url=website)

    for agency_key, agency in agencies.items():
        if agency is default_agency:
            yield agency
            continue

        wikidata_id = wikidata_ids.get(agency_key)
        wikidata_label, wikidata_website = None, None
        if wikidata_id and (agency.agency_name is None or agency.agency_url is None):
            wikidata_label, wikidata_website = get_wikidata_info(wikidata_id)
        yield agency._replace(
            agency_name=agency.agency_name or wikidata_label or agency_key,
            agency_url=agency.agency_url
            or wikidata_website
            or default_agency.agency_url,
        )


def get_agency_id(osm_line, config):
    """Get the agency id from tags. Used in other builders to link to the right agency"""
    use_network_as_agency = config["use_network_as_agency"]
    default_agency = config["default_agency_to_use"]

    tag_for_agency_id = "operator"

    if use_network_as_agency:
        tag_for_agency_id = "network"

    return get_agency_key(osm_line, tag_for_agency_id) or default_agency.agency_id


def get_agency_key(osm_line, tag):
    """Agency id: the tag value, or the wikidata id of that tag as a fallback"""
    return osm_line.tags.get(tag) or osm_line.tags.get("{}:wikidata".format(tag))
