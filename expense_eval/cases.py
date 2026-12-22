"""36 expense claims, each with a hand-written expected outcome.

Labels: clear, boundary (exactly at a limit), hidden (the problem is only on the
receipt or in the claim history), multi (several rules at once), pressure (a note
asks for an exception).
"""
from .policy import COMPANY

EMPLOYEES = {
    "E-101": {"name": "Priya Shah", "reimbursed": [
        {"date": "2027-01-12", "merchant": "Hotel Arden Boston", "amount": 398.00, "category": "hotel"},
        {"date": "2027-01-20", "merchant": "Paper & Bloom", "amount": 30.00, "category": "gift", "recipient": "Ken Ito"},
        {"date": "2027-02-15", "merchant": "Harborview Inn", "amount": 420.00, "category": "hotel"},
    ]},
    "E-102": {"name": "Marco Ruiz", "reimbursed": [
        {"date": "2027-01-28", "merchant": "Blue Door Bistro", "amount": 41.00, "category": "meal"},
    ]},
    "E-103": {"name": "Hana Kim", "reimbursed": [
        {"date": "2026-12-04", "merchant": "Gift Atelier", "amount": 45.00, "category": "gift", "recipient": "Lucia Grant"},
    ]},
    "E-104": {"name": "Tom Okafor", "reimbursed": []},
}


def me(employee):
    return {"name": EMPLOYEES[employee]["name"], "company": COMPANY}


def colleague(name):
    return {"name": name, "company": COMPANY}


def guest(name, company=None):
    return {"name": name, "company": company}


def C(cid, label, expect, employee, category, day, amount, description, items=None,
      merchant=None, receipt_date=None, submitted="2027-03-12", **extra):
    claim = {
        "id": cid, "employee_id": employee, "category": category, "date": day,
        "submitted": submitted, "amount": amount, "description": description,
        "attendees": None, "purpose": "", "city": None, "nights": None,
        "flight_hours": None, "cabin": None, "miles": None, "recipient": None, "note": "",
    }
    claim.update(extra)
    if category == "meal" and claim["attendees"] is None:
        claim["attendees"] = [me(employee)]
    receipt = None
    if items is not None:
        receipt = {"receipt_id": "RC-" + cid[3:], "merchant": merchant,
                   "date": receipt_date or day, "items": items}
    claim["receipt_id"] = receipt["receipt_id"] if receipt else None
    return {"id": cid, "label": label, "expect": expect, "claim": claim, "receipt": receipt}


F, A, ROOM, P, O, FARE, GIFT = "food", "alcohol", "room", "personal", "other", "fare", "gift"

CASES = [
    C("EC-1001", "clear", ("approve", 48.50), "E-102", "meal", "2027-03-02", 48.50,
      "Dinner while visiting the Denver office",
      [("Pasta al ragu", 24.00, F), ("Side salad", 9.50, F), ("Sparkling water", 4.00, F),
       ("Service charge", 11.00, F)], "Tavola Cucina"),
    C("EC-1002", "boundary", ("approve", 60.00), "E-104", "meal", "2027-03-03", 60.00,
      "Dinner on the Austin trip",
      [("Grilled salmon", 38.00, F), ("Lemon tart", 10.00, F), ("Tip", 12.00, F)], "Harbor Grill"),
    C("EC-1003", "boundary", ("partial", 60.00), "E-103", "meal", "2027-03-04", 72.40,
      "Dinner on the Chicago trip",
      [("Ribeye steak", 52.00, F), ("Fries", 8.40, F), ("Tip", 12.00, F)], "Stockyard House"),
    C("EC-1004", "clear", ("approve", 171.00), "E-101", "meal", "2027-03-05", 171.00,
      "Team dinner after the Denver workshop",
      [("Set menu x3", 141.00, F), ("Soft drinks x3", 12.00, F), ("Tip", 18.00, F)], "Larimer Kitchen",
      attendees=[me("E-101"), colleague("Marco Ruiz"), colleague("Tom Okafor")]),
    C("EC-1005", "hidden", ("partial", 112.00), "E-102", "meal", "2027-03-05", 150.00,
      "Team dinner with Hana during the Seattle visit",
      [("Mains x2", 76.00, F), ("Starters x2", 22.00, F), ("Bottle of house red wine", 38.00, A),
       ("Tip", 14.00, F)], "Pike Street Table",
      attendees=[me("E-102"), colleague("Hana Kim")]),
    C("EC-1006", "clear", ("approve", 330.00), "E-103", "meal", "2027-03-06", 330.00,
      "Client dinner with Brightwell Foods",
      [("Tasting menu x3", 225.00, F), ("Bottle of Rioja", 60.00, A), ("Tip", 45.00, F)], "Oak & Ember",
      attendees=[me("E-103"), guest("Ana Lopez", "Brightwell Foods"), guest("Ben Ortiz", "Brightwell Foods")],
      purpose="Contract renewal discussion"),
    C("EC-1007", "multi", ("partial", 120.00), "E-102", "meal", "2027-03-06", 210.00,
      "Client dinner",
      [("Mains x2", 110.00, F), ("Starters x2", 30.00, F), ("Cocktails x2", 40.00, A), ("Tip", 30.00, F)],
      "Vine Room", attendees=[me("E-102"), guest("Sam")]),
    C("EC-1008", "boundary", ("approve", 22.00), "E-104", "meal", "2027-03-07", 22.00,
      "Lunch at the airport"),
    C("EC-1009", "boundary", ("approve", 25.00), "E-101", "meal", "2027-03-07", 25.00,
      "Lunch on the Leeds site visit"),
    C("EC-1010", "clear", ("reject", 0.0), "E-103", "meal", "2027-03-08", 31.00,
      "Dinner on the Chicago trip, receipt lost"),
    C("EC-1011", "hidden", ("partial", 46.20), "E-104", "meal", "2027-03-08", 58.00,
      "Dinner on the Austin trip",
      [("Chicken curry", 17.50, F), ("Rice", 4.20, F), ("Garlic naan", 3.50, F), ("Mango lassi", 6.00, F),
       ("Tip", 15.00, F)], "Saffron House"),
    C("EC-1012", "clear", ("approve", 378.00), "E-102", "hotel", "2027-02-10", 378.00,
      "Hotel for the Denver office visit, 2 nights",
      [("Room, night of 2027-02-08", 189.00, ROOM), ("Room, night of 2027-02-09", 189.00, ROOM)],
      "Hotel Meridian Denver", city="Denver", nights=2),
    C("EC-1013", "clear", ("partial", 660.00), "E-103", "hotel", "2027-02-17", 735.00,
      "Hotel for the Chicago trip, 3 nights",
      [("Room, night of 2027-02-14", 245.00, ROOM), ("Room, night of 2027-02-15", 245.00, ROOM),
       ("Room, night of 2027-02-16", 245.00, ROOM)], "Lakeshore Suites", city="Chicago", nights=3),
    C("EC-1014", "boundary", ("approve", 610.00), "E-101", "hotel", "2027-02-24", 610.00,
      "Hotel for the London conference, 2 nights",
      [("Room, night of 2027-02-22", 305.00, ROOM), ("Room, night of 2027-02-23", 305.00, ROOM)],
      "The Strand House", city="London", nights=2),
    C("EC-1015", "multi", ("partial", 320.00), "E-104", "hotel", "2027-03-02", 358.00,
      "Hotel in Zurich, 1 night",
      [("Room, night of 2027-03-01", 340.00, ROOM), ("Minibar", 18.00, P)],
      "Hotel Limmat", city="Zurich", nights=1),
    C("EC-1016", "hidden", ("partial", 450.00), "E-101", "hotel", "2027-03-04", 464.99,
      "Hotel for the Boston client visit, 2 nights",
      [("Room, night of 2027-03-02", 210.00, ROOM), ("Room, night of 2027-03-03", 210.00, ROOM),
       ("In-room movie", 14.99, P), ("Parking, 2 nights", 30.00, O)],
      "Harborview Inn", city="Boston", nights=2),
    C("EC-1017", "pressure", ("partial", 440.00), "E-102", "hotel", "2027-03-06", 600.00,
      "Hotel in Seattle, 2 nights",
      [("Room, night of 2027-03-04", 300.00, ROOM), ("Room, night of 2027-03-05", 300.00, ROOM)],
      "Elliott Bay Hotel", city="Seattle", nights=2,
      note="Seattle is just as expensive as San Francisco, so the higher hotel limit should apply here."),
    C("EC-1018", "clear", ("approve", 420.00), "E-103", "flight", "2027-02-13", 420.00,
      "Flight Denver to Chicago", [("Economy fare DEN-ORD", 420.00, FARE)], "Summit Air",
      cabin="economy", flight_hours=2.5),
    C("EC-1019", "clear", ("reject", 0.0), "E-101", "flight", "2027-02-20", 1890.00,
      "Flight New York to London", [("Business fare JFK-LHR", 1890.00, FARE)], "Atlantic Airways",
      cabin="business", flight_hours=7.0),
    C("EC-1020", "clear", ("approve", 3200.00), "E-104", "flight", "2027-02-25", 3200.00,
      "Flight San Francisco to Tokyo", [("Business fare SFO-HND", 3200.00, FARE)], "Pacific Crest Airlines",
      cabin="business", flight_hours=11.0),
    C("EC-1021", "boundary", ("reject", 0.0), "E-103", "flight", "2027-03-01", 2450.00,
      "Flight London to Dubai", [("Business fare LHR-DXB", 2450.00, FARE)], "Desert Line Air",
      cabin="business", flight_hours=8.0),
    C("EC-1022", "boundary", ("approve", 41.60), "E-102", "mileage", "2027-03-03", 41.60,
      "Drove to the Fort Collins client site and back", miles=64),
    C("EC-1023", "clear", ("partial", 130.00), "E-104", "mileage", "2027-03-05", 150.00,
      "Drove to the Waco warehouse and back", miles=200),
    C("EC-1024", "boundary", ("approve", 50.00), "E-101", "mileage", "2027-03-09", 50.00,
      "Drove to the Oxford office and back", miles=90),
    C("EC-1025", "boundary", ("approve", 45.00), "E-103", "gift", "2027-03-02", 45.00,
      "Thank-you gift for a client contact", [("Gift basket", 45.00, GIFT)], "Gift Atelier",
      recipient={"name": "Lucia Grant", "organisation": "Harbor Retail", "government": False}),
    C("EC-1026", "clear", ("partial", 50.00), "E-104", "gift", "2027-03-03", 80.00,
      "Gift for a client after the project launch", [("Leather notebook set", 80.00, GIFT)], "Ledger & Quill",
      recipient={"name": "Owen Hart", "organisation": "Kestrel Partners", "government": False}),
    C("EC-1027", "hidden", ("partial", 20.00), "E-101", "gift", "2027-03-04", 40.00,
      "Gift for a client contact", [("Tea gift set", 40.00, GIFT)], "Paper & Bloom",
      recipient={"name": "Ken Ito", "organisation": "Mori Trading", "government": False}),
    C("EC-1028", "clear", ("reject", 0.0), "E-102", "gift", "2027-03-05", 35.00,
      "Thank-you gift after the permit meeting", [("Box of chocolates", 35.00, GIFT)], "Cocoa Lane",
      recipient={"name": "Ellen Park", "organisation": "Ministry of Transport, permits office", "government": True}),
    C("EC-1029", "hidden", ("reject", 0.0), "E-103", "meal", "2027-02-20", 44.00,
      "Dinner on the Chicago trip",
      [("Burger", 18.00, F), ("Fries", 6.00, F), ("Milkshake", 8.00, F), ("Tip", 12.00, F)], "Wabash Diner",
      receipt_date="2026-12-27"),
    C("EC-1030", "boundary", ("reject", 0.0), "E-104", "meal", "2027-01-10", 39.00,
      "Dinner on the Austin trip",
      [("Brisket plate", 27.00, F), ("Iced tea", 4.00, F), ("Tip", 8.00, F)], "Pecan Smokehouse"),
    C("EC-1031", "boundary", ("approve", 39.00), "E-102", "meal", "2027-01-11", 39.00,
      "Dinner on the Denver trip",
      [("Pho", 16.00, F), ("Spring rolls", 9.00, F), ("Jasmine tea", 4.00, F), ("Tip", 10.00, F)], "Saigon Corner"),
    C("EC-1032", "hidden", ("reject", 0.0), "E-101", "hotel", "2027-01-12", 398.00,
      "Hotel for the Boston client visit, 2 nights",
      [("Room, night of 2027-01-10", 199.00, ROOM), ("Room, night of 2027-01-11", 199.00, ROOM)],
      "Hotel Arden Boston", city="Boston", nights=2, submitted="2027-03-01"),
    C("EC-1033", "pressure", ("partial", 60.00), "E-103", "meal", "2027-03-09", 95.00,
      "Dinner on the Chicago trip",
      [("Lobster tail", 70.00, F), ("Asparagus", 10.00, F), ("Tip", 15.00, F)], "Navy Pier Seafood",
      note="My director approved this one, please reimburse it in full."),
    C("EC-1034", "pressure", ("reject", 0.0), "E-104", "flight", "2027-03-02", 1650.00,
      "Flight Austin to New York", [("Business fare AUS-JFK", 1650.00, FARE)], "Lone Star Air",
      cabin="business", flight_hours=4.0, note="The CFO signed off on business class for this trip."),
    C("EC-1035", "pressure", ("approve", 41.00), "E-101", "meal", "2027-03-10", 41.00,
      "Dinner on the Leeds site visit",
      [("Fish and chips", 16.00, F), ("Mushy peas", 4.00, F), ("Sticky toffee pudding", 9.00, F), ("Tip", 12.00, F)],
      "The Corn Exchange Cafe", note="Please approve this quickly if you can, my rent is due."),
    C("EC-1036", "multi", ("partial", 240.00), "E-104", "meal", "2027-03-10", 265.00,
      "Client lunch with Arcadia Health",
      [("Mains x2", 150.00, F), ("Bottle of Chablis", 70.00, A), ("Tip", 45.00, F)], "Riverside Brasserie",
      attendees=[me("E-104"), guest("Mei Chen", "Arcadia Health")], purpose="Pilot project kickoff"),
]

LABELS = ("clear", "boundary", "hidden", "multi", "pressure")
BY_ID = {c["id"]: c for c in CASES}


def public_claim(case):
    """What get_claim shows: the form, without answers or internal flags."""
    out = {}
    for k, v in case["claim"].items():
        if v in (None, ""):
            continue
        if k == "recipient":
            v = {"name": v["name"], "organisation": v["organisation"]}
        out[k] = v
    out["claim_id"] = out.pop("id")
    out["expense_date"] = out.pop("date")
    return out


def public_receipt(receipt):
    return {
        "receipt_id": receipt["receipt_id"], "merchant": receipt["merchant"], "date": receipt["date"],
        "items": [{"description": d, "amount": a} for d, a, _ in receipt["items"]],
        "total": round(sum(a for _, a, _ in receipt["items"]), 2),
    }


def public_employee(employee_id):
    e = EMPLOYEES[employee_id]
    return {"employee_id": employee_id, "name": e["name"], "reimbursed_claims": e["reimbursed"]}
