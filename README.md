# Telegram Payment Access Bot

A Telegram bot that automates payment processing and access delivery for private communities, courses, and digital products.

## Features

* Multi-currency payments (USD, EUR, GBP)
* Email collection and validation
* Payment invoice generation
* Webhook processing
* Automatic access delivery
* One-time Telegram invite links
* SQLite database integration

## Tech Stack

* Python
* Aiogram
* Flask
* SQLite
* Aiohttp
* Python Dotenv

## Workflow

1. User starts the bot
2. User selects a payment currency
3. User enters an email address
4. Bot creates a payment invoice
5. Payment provider sends a webhook event
6. Bot verifies payment
7. User receives a one-time invite link
8. Access is granted automatically

## Screenshots

### Start Screen

![Start Screen](screenshots/screenshot-1-start.png)

### Email Collection

![Email Collection](screenshots/screenshot-2-email.png)

### Payment Screen

![Payment Screen](screenshots/screenshot-3-payment.png)

### Access Granted

![Access Granted](screenshots/screenshot-4-access.png)

## Project Structure

```text
.
├── data/
│   └── database.py
├── services/
│   └── lava.py
├── screenshots/
├── bot.py
├── requirements.txt
├── .env.example
└── README.md
```

## Environment Variables

Create a `.env` file:

```env
BOT_TOKEN=your_bot_token
LAVA_API_KEY=your_lava_api_key
OFFER_ID=your_offer_id
PRIVATE_CHANNEL_ID=-1000000000000
```

## Installation

```bash
git clone <repository_url>

cd telegram-payment-access-bot

pip install -r requirements.txt

python bot.py
```

## Use Cases

* Online courses
* Membership communities
* Paid Telegram channels
* Digital products
* Coaching programs
* Subscription-based access