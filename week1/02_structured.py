"""Day 4-5 exercise (yours to write): messy receipt text in, clean JSON out.

Steps:
1. Copy the client setup (base_url, key, model) from 01_hello_llm.py.
2. Write a system prompt that says: return ONLY JSON with keys
   vendor, date (YYYY-MM-DD), currency, items [{name, qty, price}], total.
3. Pass response_format={"type": "json_object"} to chat.completions.create.
4. json.loads() the reply and check that the item prices add up to the total.
5. Try it on 3 real receipts or invoices (copy the text from your email or photos).
"""

RECEIPT = """
================================================================
                     LAGOS ONLINE MART LTD.                     
              Plot 14, Admiralty Way, Lekki Phase 1             
                      Lagos, Nigeria                            
              Email: support@lagosonlinemart.ng                 
                    Phone: +234 800 000 0000                    
================================================================
                      PURCHASE RECEIPT                          
----------------------------------------------------------------
Order ID:        #NG-9482710                                    
Date:            07 Dec 2026                                    
Time:            23:30 WAT                                      
Payment Method:  Paystack (Card ending in **** 4821)            
Status:          PAID                                           
----------------------------------------------------------------
BILLED TO:                                                      
Customer Name:   Chinedu Okafor                                 
Delivery Addr:   22 Allen Avenue, Ikeja, Lagos                  
Phone:           +234 803 000 0000                              
================================================================
QTY   ITEM DESCRIPTION                      UNIT (₦)   TOTAL (₦)
----------------------------------------------------------------
 2    Wireless Bluetooth Earbuds            18,500.00  37,000.00
 1    20,000mAh Fast-Charge Power Bank      24,000.00  24,000.00
 3    Cotton Crew-Neck T-Shirts (Assorted)   7,500.00  22,500.00
 1    Stainless Steel Insulated Flask       11,000.00  11,000.00
 2    USB-C Braided Charging Cable (2m)      3,250.00   6,500.00
----------------------------------------------------------------
                                    Subtotal:        ₦101,000.00
                                    VAT (7.5%):        ₦7,575.00
                                    Delivery Fee:      ₦3,500.00
                                    Discount:             -₦0.00
================================================================
                                    GRAND TOTAL:     ₦112,075.00
================================================================
           Thank you for shopping with us!                      
   Items purchased are eligible for return within 7 days.       
================================================================
"""

# TODO: your code here
import os, json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
                api_key=os.getenv("GEMINI_API_KEY"), timeout=60, max_retries=1)
model = os.getenv("LLM_MODEL", "gemini-flash-lite-latest")

INSTRUCTIONS = """You extract structured data from shop receipts.

Return ONLY valid JSON with these keys:
vendor, date, currency, items, tax, subtotal, fees, discount, total.
fees = delivery, shipping or service charges added (0 if none).
discount = amount taken off, as a positive number (0 if none).

Each item must contain:
- name: product name
- qty: quantity purchased
- price: final line amount printed on the receipt

IMPORTANT:
1. Do not invent or modify prices.
2. Do not calculate missing values.
3. Preserve the exact printed amounts.
4. If the item prices do not add up to the
   printed subtotal, preserve both values.
5. The price field represents the line total,
   not the unit price.
6. Use YYYY-MM-DD for dates.
7. Short dates like 12/03/26 are DD/MM/YY.
8. Put "working" first: list each item with its amount, add them up step by step,
   then compare with the printed subtotal and total. Fill in the other keys after. """

EXAMPLE_1 = """CEDAR GRILL - ABUJA
Date: 2026-11-14
1x Grilled Chicken Bowl    ₦12,500
1x Sparkling Water          ₦2,000
Subtotal                   ₦14,500
Loyalty Promo (-15%)       -₦2,175
VAT (7.5%)                    ₦924
TOTAL PAID                 ₦13,249"""

ANSWER_1 = {
    "working": [
        "Items: Grilled Chicken Bowl 12500, Sparkling Water 2000",
        "12500 + 2000 = 14500, matches printed subtotal 14500",
        "14500 - 2175 discount + 924 VAT = 13249, matches printed total 13249",
    ],
    "vendor": "CEDAR GRILL - ABUJA",
    "date": "2026-11-14",
    "currency": "NGN",
    "items": [
        {"name": "Grilled Chicken Bowl", "qty": 1, "price": 12500},
        {"name": "Sparkling Water", "qty": 1, "price": 2000},
    ],
    "subtotal": 14500,
    "discount": 2175,
    "tax": 924,
    "fees": 0,
    "total": 13249,
}

EXAMPLE_2 = """KADUNA HARDWARE SUPPLY
12/03/26  14:22
2x Brass Padlock @ 9,500   ₦19,000
1x Steel Tape Measure      ₦11,000
VAT                         ₦2,250
GRAND TOTAL                ₦32,250
Card Ending *4910
"""   

ANSWER_2 = {
    "working": [
        "Items: Brass Padlock 19000, Steel Tape Measure 11000",
        "19000 + 11000 = 30000, no printed subtotal to compare",
        "30000 + 2250 VAT = 32250, matches printed total 32250",
    ],
    "vendor": "KADUNA HARDWARE SUPPLY",
    "date": "2026-03-12",        # DD/MM/YY, so 12/03/26 is 2026-03-12
    "currency": "NGN",
    "items": [
        {"name": "Brass Padlock", "qty": 2, "price": 19000},
        {"name": "Steel Tape Measure", "qty": 1, "price": 11000}
    ],
    "subtotal": None,   # not printed, so None (it becomes null in JSON)
    "discount": None,
    "tax": 2250,
    "fees": None,
    "total": 32250,
}



resp = client.chat.completions.create(model=model, messages=[
    {"role": "system", "content": INSTRUCTIONS},
    {"role": "user", "content": EXAMPLE_1},
    {"role": "assistant", "content": json.dumps(ANSWER_1)},
    {"role": "user", "content": EXAMPLE_2},
    {"role": "assistant", "content": json.dumps(ANSWER_2)},
    {"role": "user", "content": RECEIPT}],
    response_format={"type": "json_object"})

if resp.usage:
    print(f"[{model} · tokens: {resp.usage.prompt_tokens} in, {resp.usage.completion_tokens} out]")

data = json.loads(resp.choices[0].message.content)
print(json.dumps(data, indent=2))

from decimal import Decimal
import re

def money(value):
    cleaned = re.sub(r"[^\d.]", "", str(value or 0))
    return Decimal(cleaned or "0")

item_sum = sum(money(item["price"]) for item in data["items"])
subtotal = money(data.get("subtotal"))
tax = money(data.get("tax"))
fees = money(data.get("fees"))
discount = money(data.get("discount"))
total = money(data.get("total"))

if not data.get("subtotal"):
    subtotal = total - tax - fees + discount

print("\n--- VALIDATION REPORT ---")
print("Items sum:", item_sum)
print("Subtotal:", subtotal)
print("Tax:", tax, "| Fees:", fees, "| Discount:", discount)
print("Total:", total)

print("ITEM VALIDATION: PASS" if item_sum == subtotal else "ITEM VALIDATION: REVIEW REQUIRED")
print("TOTAL VALIDATION: PASS" if subtotal + tax + fees - discount == total else "TOTAL VALIDATION: REVIEW REQUIRED")