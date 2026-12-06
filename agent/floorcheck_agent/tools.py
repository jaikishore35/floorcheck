"""Two fixed tools for the FloorCheck agent. Made-up data only."""
import datetime
import logging
import uuid

PO_TABLE = {  # read-only sample purchase orders
    "PO-2001": {"item": "Bottle caps", "expected_qty": 24},
    "PO-2002": {"item": "Tool kits", "expected_qty": 10},
    "PO-2003": {"item": "Gloves", "expected_qty": 50},
}
_SAVED = {}      # fallback if Firestore is not available
_MEMORY = []


def _norm(po_id: str) -> str:
    digits = "".join(ch for ch in str(po_id) if ch.isdigit())
    return f"PO-{digits}" if digits else ""


def check_po(po_id: str, counted_qty: int) -> dict:
    """Look up a purchase order (read-only) and compare the worker's count.

    Args:
        po_id: Purchase order number the worker said, for example PO-2001 or 2001.
        counted_qty: The quantity the worker counted.

    Returns:
        A dict with status 'PASS', 'FAIL' or 'UNSURE' and a short reason.
    """
    po = PO_TABLE.get(_norm(po_id))
    if po is None:
        return {"status": "UNSURE", "reason": "PO number not found. Ask the worker to repeat it."}
    ok = int(counted_qty) == po["expected_qty"]
    return {"status": "PASS" if ok else "FAIL", "po_id": _norm(po_id), "item": po["item"],
            "expected_qty": po["expected_qty"],
            "reason": f"Counted {counted_qty}, PO expects {po['expected_qty']}"}


def save_inspection(po_id: str, counted_qty: int, verdict: str, details: str, confirm: bool) -> dict:
    """Save an inspection record. Only call after the worker has said yes.

    Args:
        po_id: Purchase order number.
        counted_qty: Quantity counted by the worker.
        verdict: ACCEPT, HOLD or NEEDS_SUPERVISOR.
        details: One line listing each check and its result.
        confirm: True only if the worker has explicitly confirmed saving.

    Returns:
        A dict with the saved record id, or an error if not confirmed.
    """
    if confirm is not True:
        return {"error": "Not saved. Ask the worker to confirm first."}
    if verdict not in ("ACCEPT", "HOLD", "NEEDS_SUPERVISOR"):
        return {"error": "Verdict must be ACCEPT, HOLD or NEEDS_SUPERVISOR."}
    key = (_norm(po_id), int(counted_qty), verdict, details)
    if key in _SAVED:                      # same record twice: no second write
        return {"id": _SAVED[key], "already_saved": True}
    rid = uuid.uuid4().hex[:10]
    rec = {"id": rid, "created": datetime.datetime.now().isoformat(timespec="seconds"),
           "po_id": _norm(po_id), "counted_qty": int(counted_qty), "verdict": verdict, "details": details[:500]}
    stored = "memory"
    try:
        from google.cloud import firestore
        firestore.Client().collection("inspections").document(rid).set(rec)
        stored = "firestore"
    except Exception as err:
        logging.warning("Firestore not used (%s). Keeping record in memory and logs.", type(err).__name__)
        _MEMORY.append(rec)
    logging.info("INSPECTION_SAVED %s", rec)
    _SAVED[key] = rid
    return {"id": rid, "stored_in": stored}


def list_inspections() -> dict:
    """Return up to 10 recent saved inspections."""
    try:
        from google.cloud import firestore
        docs = firestore.Client().collection("inspections").order_by("created", direction="DESCENDING").limit(10).stream()
        return {"inspections": [d.to_dict() for d in docs]}
    except Exception:
        return {"inspections": _MEMORY[-10:][::-1]}
