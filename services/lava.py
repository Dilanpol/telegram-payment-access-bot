import aiohttp
import os

from dotenv import load_dotenv

load_dotenv()

LAVA_API_KEY = os.getenv("LAVA_API_KEY")

OFFER_ID = os.getenv("OFFER_ID")


async def create_invoice(
    email: str,
    currency: str,
    amount: int
):

    url = "https://gate.lava.top/api/v3/invoice"

    headers = {
        "X-Api-Key": LAVA_API_KEY,
        "Content-Type": "application/json"
    }

    payload = {
        "email": email,
        "offerId": OFFER_ID,
        "currency": currency,
        "amount": amount
    }

    timeout = aiohttp.ClientTimeout(total=15)

    async with aiohttp.ClientSession(timeout=timeout) as session:

        async with session.post(
            url,
            json=payload,
            headers=headers,
        ) as response:

            data = await response.json()

            return data