import pandas as pd
from typing import Dict, Any, Optional

# Table A: Transactions Data
transactions_data = [
    {
        "transaction_id": "TXN_99812",
        "user_id": "USR_402",
        "amount": 1450.00,
        "currency": "USD",
        "merchant_name": "Luxury Duty Free",
        "merchant_category": "Retail / Duty Free",
        "location": "London, UK",
        "timestamp": "2026-07-29T10:15:00Z",
        "card_present": False,
        "ip_address": "185.220.101.4",
        "ip_is_proxy": True,
        "ip_type": "Tor Exit Node",
        "device_id": "DEV_88219_UNKNOWN"
    },
    {
        "transaction_id": "TXN_99811",
        "user_id": "USR_402",
        "amount": 42.50,
        "currency": "USD",
        "merchant_name": "Target Store",
        "merchant_category": "Groceries / General Merchandise",
        "location": "Minneapolis, USA",
        "timestamp": "2026-07-29T09:45:00Z",
        "card_present": True,
        "ip_address": "12.180.22.1",
        "ip_is_proxy": False,
        "ip_type": "Residential ISP",
        "device_id": "DEV_USR402_IPHONE"
    },
    {
        "transaction_id": "TXN_99810",
        "user_id": "USR_109",
        "amount": 3100.00,
        "currency": "USD",
        "merchant_name": "Crypto Exchange Online",
        "merchant_category": "Financial Services",
        "location": "Lagos, Nigeria",
        "timestamp": "2026-07-28T22:00:00Z",
        "card_present": False,
        "ip_address": "197.210.64.2",
        "ip_is_proxy": True,
        "ip_type": "Commercial VPN",
        "device_id": "DEV_99102_MACBOOK"
    }
]

# Table B: Customer Profiles Data
customer_profiles_data = [
    {
        "user_id": "USR_402",
        "full_name": "Alice Smith",
        "email": "alice.smith@example.com",
        "home_city": "Minneapolis, USA",
        "account_age_months": 48,
        "risk_tier": "Low Risk Customer",
        "avg_monthly_spend": 3200.00,
        "avg_transaction_amt": 120.00,
        "last_known_location": "Minneapolis, USA"
    },
    {
        "user_id": "USR_109",
        "full_name": "Bob Johnson",
        "email": "bob.johnson@example.com",
        "home_city": "Chicago, USA",
        "account_age_months": 12,
        "risk_tier": "Standard",
        "avg_monthly_spend": 1500.00,
        "avg_transaction_amt": 85.00,
        "last_known_location": "Chicago, USA"
    }
]

transactions = pd.DataFrame(transactions_data)
customer_profiles = pd.DataFrame(customer_profiles_data)

def get_transaction_details(txn_id: str) -> Optional[Dict[str, Any]]:
    """Lookup a transaction and its associated customer profile by transaction ID."""
    match = transactions[transactions['transaction_id'] == txn_id]
    if match.empty:
        return None
    
    txn_record = match.iloc[0].to_dict()
    user_id = txn_record.get('user_id')
    
    profile_match = customer_profiles[customer_profiles['user_id'] == user_id]
    profile_record = profile_match.iloc[0].to_dict() if not profile_match.empty else {}
    
    return {
        "transaction": txn_record,
        "customer_profile": profile_record
    }
