import re

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ExtractRequest(BaseModel):
    text: str


class ExtractResponse(BaseModel):
    vendor: str
    amount: float
    currency: str
    date: str


@app.get("/")
def root():
    return {"message": "Invoice extractor running"}


@app.post("/extract", response_model=ExtractResponse)
def extract(req: ExtractRequest):

    text = req.text.strip()

    if not text:
        return ExtractResponse(
            vendor="",
            amount=0.0,
            currency="",
            date=""
        )

    # -------- date --------

    date_match = re.search(r"2026-\d{2}-\d{2}", text)

    date = date_match.group(0) if date_match else ""

    # -------- currency --------

    currency_match = re.search(r"\b(USD|EUR|GBP)\b", text, re.I)

    currency = (
        currency_match.group(1).upper()
        if currency_match
        else ""
    )

    # -------- amount --------

    amount_match = re.search(
        r"(\d+(?:\.\d+)?)",
        text
    )

    amount = (
        float(amount_match.group(1))
        if amount_match
        else 0.0
    )

    # -------- vendor --------

    vendor = ""

    patterns = [
        r"Vendor[:\-]?\s*(.+)",
        r"From[:\-]?\s*(.+)",
        r"Supplier[:\-]?\s*(.+)",
    ]

    for p in patterns:

        m = re.search(p, text, re.I)

        if m:
            vendor = m.group(1).split("\n")[0].strip()
            break

    if not vendor:

        for line in text.splitlines():

            line = line.strip()

            if (
                len(line) > 3
                and not re.search(r"\d", line)
            ):
                vendor = line
                break

    return ExtractResponse(
        vendor=vendor,
        amount=amount,
        currency=currency,
        date=date,
    )