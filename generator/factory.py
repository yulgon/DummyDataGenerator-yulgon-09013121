import random

SAMPLE_NAMES = ["Sample A", "Sample B", "Sample C", "Sample D", "Sample E"]
CUSTOMER_NAMES = ["Acme", "Globex", "Initech", "Umbrella", "Stark"]


def make_sample():
    return {
        "name": random.choice(SAMPLE_NAMES),
        "avg_production_time": round(random.uniform(1.0, 5.0), 1),
        "yield_rate": round(random.uniform(0.7, 1.0), 2),
        "stock": random.randint(0, 100),
    }


def make_order(sample_id):
    return {
        "sample_id": sample_id,
        "customer": random.choice(CUSTOMER_NAMES),
        "qty": random.randint(1, 20),
        "status": "RESERVED",
    }
