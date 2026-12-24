import lxml.etree as ET

def parse_xml(xml_string: str) -> ET.Element:
    """Parse an XML string into an ElementTree Element."""
    return ET.fromstring(xml_string.encode("utf-8"))

def extract_embedded_symbols(xml_string: str) -> dict[str, dict]:
    parser = ET.XMLParser(strip_cdata=False)
    root = ET.fromstring(xml_string.encode('utf-16'), parser)

    embedded_symbols = {}
    # local name ensures we find the tag regardless of the namespace
    for el in root.xpath(".//*[local-name()='EmbeddedSymbol']"):
        name = el.get("Name", "")
        ref = el.get("EmbeddedSymbolReference", "").removeprefix("Symbol:")
        # Extract custom properties for the symbol
        custom_properties = {}
        for prop in el.xpath(".//*[local-name()='CustomProperty']"):
            exprs = prop.xpath(".//*[local-name()='Expression']")
            if "Text" in exprs[0].attrib:
                value = exprs[0].get("Text", "") if exprs else ""
                mode = "Text"
            elif "Expression" in exprs[0].attrib:
                value = exprs[0].get("Expression", "") if exprs else ""
                mode = "Expression"
            custom_properties[prop.get("Name", "")] = {"value": value, "mode": mode}

        embedded_symbols[name] = {
            "name": name,
            "parent": ref,
            "customProperties" : custom_properties,
            "element": ET.tostring(el, encoding="unicode"),
        }

    return embedded_symbols