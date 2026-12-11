"""Offline LDR checks against PIDX guideline 04-974-25-50-2023, pp. 1–2.

This is an independent review aid. Supply the official local schema for XSD
validation. The official schemas and examples are not distributed here.
"""

import argparse
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

from lxml import etree


NS = {"p": "http://www.pidx.org/schema/ds/v5.02"}
GUIDELINE = "04-974-25-50-2023, pages 1–2"
SOURCE = "https://pidx.org/standards/"


def read_xml(path):
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    document = etree.parse(str(path), parser)
    if document.docinfo.doctype:
        raise ValueError("DTD declarations are outside this checker's supported inputs.")
    return document


def check(path, schema_path=None, previous_path=None):
    document = read_xml(path)
    findings = []

    def record(rule, status, node, message):
        findings.append({"rule": rule, "status": status,
                         "line": node.sourceline if node is not None else None,
                         "xpath": document.getpath(node) if node is not None else None,
                         "message": message, "source": SOURCE,
                         "document": GUIDELINE})

    root = document.getroot()
    if root.tag != "{" + NS["p"] + "}LoadingDeliveryReceipt":
        record("LDR-ROOT", "fail", root, "Expected the supported PIDX LDR root and namespace.")
        return {"status": "fail", "findings": findings}

    if schema_path:
        schema = etree.XMLSchema(read_xml(schema_path))
        valid = schema.validate(document)
        record("XSD", "pass" if valid else "fail", root,
               "Official supplied schema validation." if valid else str(schema.error_log))
    else:
        record("XSD", "not_checked", root, "No official local schema supplied.")

    previous = read_xml(previous_path) if previous_path else None
    postings = root.findall("p:Body/p:Posting", NS)
    if not postings:
        record("LDR-POSTING", "fail", root, "No posting to check.")

    for posting in postings:
        kind = posting.findtext("p:PostingType", namespaces=NS)
        identifier = posting.findtext("p:PostingReference/p:DocumentIdentifier", namespaces=NS)
        record("LDR-TYPE", "pass" if kind in {"00", "01", "02", "03"} else "fail",
               posting, "Supported PostingType: " + str(kind))
        quantities = posting.xpath(".//p:Measurements/p:Measurement/p:Quantity", namespaces=NS)
        if not quantities:
            record("LDR-QTY", "not_exercised", posting, "No measurement quantities present.")
        for quantity in quantities:
            try:
                value = Decimal(quantity.text or "")
                valid = value.is_finite() and value >= 0
            except InvalidOperation:
                valid = False
            record("LDR-QTY", "pass" if valid else "fail", quantity,
                   "Measurement quantities must be finite and nonnegative.")
            if valid and value == 0:
                record("LDR-ZERO", "review", quantity,
                       "Zero is not negative. Confirm operational meaning; no >0 rule assumed.")

        if kind == "01":
            if previous is None:
                record("LDR-REVERSAL", "review", posting,
                       "Previous normal posting required to verify same-BOL reference.")
            else:
                matches = previous.xpath(
                    "/p:LoadingDeliveryReceipt/p:Body/p:Posting"
                    "[p:PostingType='00' and p:PostingReference/p:DocumentIdentifier=$identifier]",
                    namespaces=NS, identifier=identifier or "")
                record("LDR-REVERSAL", "pass" if identifier and matches else "fail", posting,
                       "Compare with supplied previous normal posting by BOL identifier.")
        if kind == "02":
            record("LDR-CORRECTION", "pass", posting,
                   "The guideline allows a correction with or without original-BOL reference.")
        if kind == "03":
            record("LDR-RETURN", "review", posting,
                   "PostingType denotes physical return. XML alone cannot prove the movement.")

    statuses = {item["status"] for item in findings}
    status = "pass"
    if "review" in statuses or "not_checked" in statuses or "not_exercised" in statuses:
        status = "review"
    if "fail" in statuses:
        status = "fail"
    return {"status": status, "input": str(path), "findings": findings}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xml", type=Path)
    parser.add_argument("--schema", type=Path)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.xml, args.schema, args.previous), indent=2))
