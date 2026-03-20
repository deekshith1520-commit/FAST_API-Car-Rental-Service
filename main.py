from fastapi import FastAPI, Query, status
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()


cars = [
    {"id": 1, "name": "Swift", "type": "Hatchback", "price_per_day": 1500, "is_available": True},
    {"id": 2, "name": "Creta", "type": "SUV", "price_per_day": 3000, "is_available": True},
    {"id": 3, "name": "HOnda City", "type": "Sedan", "price_per_day": 2500, "is_available": True},
    {"id": 4, "name": "Innova", "type": "MPV", "price_per_day": 3500, "is_available": False},
    {"id": 5, "name": "i20", "type": "Hatchback", "price_per_day": 1800, "is_available": True},
]

rentals = []
rental_counter = 1


def find_car(car_id):
    for car in cars:
        if car["id"] == car_id:
            return car
    return None

def calculate_rent(price, days):
    return price * days



class RentalRequest(BaseModel):
    customer_name: str = Field(..., min_length=2)
    car_id: int = Field(..., gt=0)
    days: int = Field(..., gt=0, le=30)

class NewCar(BaseModel):
    name: str
    type: str
    price_per_day: int
    is_available: bool = True


@app.get("/")
def home():
    return {"message": "Welcome to Car Rental Service"}

@app.get("/cars")
def get_cars():
    return {"total": len(cars), "cars": cars}

@app.get("/cars/summary")
def cars_summary():
    available = [c for c in cars if c["is_available"]]
    return {
        "total": len(cars),
        "available": len(available),
        "unavailable": len(cars) - len(available),
        "types": list(set(c["type"] for c in cars))
    }

@app.get("/rentals")
def get_rentals():
    return {"total": len(rentals), "rentals": rentals}


@app.post("/rent")
def rent_car(request: RentalRequest):
    global rental_counter

    car = find_car(request.car_id)
    if not car:
        return {"error": "Car not found"}

    if not car["is_available"]:
        return {"error": "Car not available"}

    total = calculate_rent(car["price_per_day"], request.days)

    rental = {
        "rental_id": rental_counter,
        "customer_name": request.customer_name,
        "car_name": car["name"],
        "days": request.days,
        "total_price": total
    }

    rentals.append(rental)
    rental_counter += 1
    car["is_available"] = False

    return rental

@app.get("/cars/filter")
def filter_cars(
    type: Optional[str] = None,
    max_price: Optional[int] = None,
    is_available: Optional[bool] = None
):
    result = cars

    if type:
        result = [c for c in result if c["type"].lower() == type.lower()]

    if max_price:
        result = [c for c in result if c["price_per_day"] <= max_price]

    if is_available is not None:
        result = [c for c in result if c["is_available"] == is_available]

    return {"count": len(result), "cars": result}



@app.post("/cars", status_code=status.HTTP_201_CREATED)
def add_car(new_car: NewCar):
    new_id = max(c["id"] for c in cars) + 1
    car = new_car.dict()
    car["id"] = new_id
    cars.append(car)
    return car

@app.put("/cars/{car_id}")
def update_car(car_id: int, price: Optional[int] = None, is_available: Optional[bool] = None):
    car = find_car(car_id)
    if not car:
        return {"error": "Car not found"}

    if price:
        car["price_per_day"] = price

    if is_available is not None:
        car["is_available"] = is_available

    return car

@app.delete("/cars/{car_id}")
def delete_car(car_id: int):
    car = find_car(car_id)
    if not car:
        return {"error": "Car not found"}

    cars.remove(car)
    return {"message": "Car deleted"}

@app.post("/return/{car_id}")
def return_car(car_id: int):
    car = find_car(car_id)
    if not car:
        return {"error": "Car not found"}

    car["is_available"] = True
    return {"message": "Car returned successfully"}



@app.get("/cars/search")
def search_cars(keyword: str):
    result = [
        c for c in cars
        if keyword.lower() in c["name"].lower()
        or keyword.lower() in c["type"].lower()
    ]
    return {"count": len(result), "cars": result}

@app.get("/cars/sort")
def sort_cars(sort_by: str = "price_per_day", order: str = "asc"):
    reverse = True if order == "desc" else False
    sorted_cars = sorted(cars, key=lambda x: x[sort_by], reverse=reverse)
    return {"cars": sorted_cars}

@app.get("/cars/page")
def paginate_cars(page: int = 1, limit: int = 2):
    start = (page - 1) * limit
    end = start + limit
    return {"cars": cars[start:end]}

@app.get("/rentals/search")
def search_rentals(customer_name: str):
    result = [
        r for r in rentals
        if customer_name.lower() in r["customer_name"].lower()
    ]
    return {"count": len(result), "rentals": result}

@app.get("/cars/browse")
def browse_cars(
    keyword: Optional[str] = None,
    sort_by: str = "price_per_day",
    order: str = "asc",
    page: int = 1,
    limit: int = 2
):
    result = cars

    if keyword:
        result = [
            c for c in result
            if keyword.lower() in c["name"].lower()
            or keyword.lower() in c["type"].lower()
        ]

    reverse = True if order == "desc" else False
    result = sorted(result, key=lambda x: x[sort_by], reverse=reverse)

    start = (page - 1) * limit
    end = start + limit

    return {"cars": result[start:end]}



@app.get("/cars/{car_id}")
def get_car(car_id: int):
    car = find_car(car_id)
    if not car:
        return {"error": "Car not found"}
    return car