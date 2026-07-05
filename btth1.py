from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

carriers = [
    {"id": 1, "code": "GHN", "name": "Giao Hang Nhanh", "max_weight_capacity": 5000, "status": "ACTIVE"},
    {"id": 2, "code": "GHTK", "name": "Giao Hang Tiet Kiem", "max_weight_capacity": 3000, "status": "ACTIVE"},
    {"id": 3, "code": "VTP", "name": "Viettel Post", "max_weight_capacity": 10000, "status": "SUSPENDED"}
]

shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]

class Carrier(BaseModel):
    code: str
    name: str = Field(..., min_length=3)
    max_weight_capacity: int = Field(..., gt=0)
    status: str


class Shipment(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int = Field(..., gt=0)
    dispatch_date: str
    shift: str


@app.post("/carriers")
def create_carrier(carrier: Carrier):
    for item in carriers:
        if item["code"] == carrier.code:
            return {
                "message": "Carrier code already exists"
            }

    if carrier.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        return {
            "message": "Invalid status"
        }

    new_carrier = {
        "id": len(carriers) + 1,
        "code": carrier.code,
        "name": carrier.name,
        "max_weight_capacity": carrier.max_weight_capacity,
        "status": carrier.status
    }

    carriers.append(new_carrier)
    return new_carrier


@app.get("/carriers")
def get_carriers(
    keyword: str = None,
    status: str = None,
    min_weight: int = None
):
    result = []

    for carrier in carriers:

        if keyword is not None:
            keyword = keyword.lower()

            if (
                keyword not in carrier["code"].lower()
                and
                keyword not in carrier["name"].lower()
            ):
                continue

        if status is not None:
            if carrier["status"] != status:
                continue

        if min_weight is not None:
            if carrier["max_weight_capacity"] < min_weight:
                continue

        result.append(carrier)

    return result


@app.get("/carriers/{carrier_id}")
def get_carrier_detail(carrier_id: int):
    for carrier in carriers:
        if carrier["id"] == carrier_id:
            return carrier

    raise HTTPException(
        status_code=404,
        detail="Carrier not found"
    )


@app.put("/carriers/{carrier_id}")
def update_carrier(
    carrier_id: int,
    carrier: Carrier
):
    for item in carriers:
        if item["id"] != carrier_id and item["code"] == carrier.code:
            return {
                "message": "Carrier code already exists"
            }

    if carrier.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        return {
            "message": "Invalid status"
        }

    for item in carriers:
        if item["id"] == carrier_id:
            item["code"] = carrier.code
            item["name"] = carrier.name
            item["max_weight_capacity"] = carrier.max_weight_capacity
            item["status"] = carrier.status

            return item

    raise HTTPException(
        status_code=404,
        detail="Carrier not found"
    )


@app.delete("/carriers/{carrier_id}")
def delete_carrier(carrier_id: int):
    for carrier in carriers:
        if carrier["id"] == carrier_id:
            carriers.remove(carrier)
            return {
                "message": "Delete successfully"
            }

    raise HTTPException(
        status_code=404,
        detail="Carrier not found"
    )


@app.post("/shipments")
def create_shipment(shipment: Shipment):
    carrier = None

    for item in carriers:
        if item["id"] == shipment.carrier_id:
            carrier = item
            break

    if carrier is None:
        return {
            "message": "Carrier not found"
        }

    if carrier["status"] != "ACTIVE":
        return {
            "message": "Carrier is not active"
        }

    if shipment.shift not in [
        "MORNING",
        "AFTERNOON",
        "NIGHT"
    ]:
        return {
            "message": "Invalid shift"
        }

    if shipment.total_weight > carrier["max_weight_capacity"]:
        return {
            "message": "Weight exceeds carrier capacity"
        }

    for item in shipments:
        if (
            item["carrier_id"] == shipment.carrier_id
            and
            item["dispatch_date"] == shipment.dispatch_date
            and
            item["shift"] == shipment.shift
        ):
            return {
                "message": "Schedule conflict"
            }

    new_shipment = {
        "id": len(shipments) + 1,
        "carrier_id": shipment.carrier_id,
        "order_reference": shipment.order_reference,
        "total_weight": shipment.total_weight,
        "dispatch_date": shipment.dispatch_date,
        "shift": shipment.shift
    }

    shipments.append(new_shipment)

    return new_shipment


@app.get("/shipments")
def get_shipments():
    return shipments