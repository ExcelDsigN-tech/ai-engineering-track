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
6. Use YYYY-MM-DD for dates."""

resp = client.chat.completions.create(model=model, messages=[
    {"role": "system", "content": INSTRUCTIONS},
    {"role": "user", "content": RECEIPT}],
    response_format={"type": "json_object"})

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