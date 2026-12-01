"""Curated mid-cap candidate universe for the Stock Intelligence scanner.

This is a starting research universe, not a guarantee that every company
remains inside the conventional $2B-$10B mid-cap range. Market capitalizations
change; refresh the list and verify current market caps before relying on it.
"""
COMPANIES = [
    {"ticker": "CROX", "name": "Crocs", "sector": "Consumer discretionary"},
    {"ticker": "CELH", "name": "Celsius Holdings", "sector": "Consumer staples"},
    {"ticker": "CHWY", "name": "Chewy", "sector": "Consumer discretionary"},
    {"ticker": "DOCS", "name": "Doximity", "sector": "Healthcare technology"},
    {"ticker": "HQY", "name": "HealthEquity", "sector": "Healthcare technology"},
    {"ticker": "RGEN", "name": "Repligen", "sector": "Life sciences"},
    {"ticker": "HALO", "name": "Halozyme Therapeutics", "sector": "Biotechnology"},
    {"ticker": "NBIX", "name": "Neurocrine Biosciences", "sector": "Biotechnology"},
    {"ticker": "IOVA", "name": "Iovance Biotherapeutics", "sector": "Biotechnology"},
    {"ticker": "FND", "name": "Floor & Decor", "sector": "Retail"},
    {"ticker": "SITE", "name": "SiteOne Landscape Supply", "sector": "Distribution"},
    {"ticker": "GMS", "name": "GMS Inc.", "sector": "Building products"},
    {"ticker": "MTH", "name": "Meritage Homes", "sector": "Homebuilding"},
    {"ticker": "TMHC", "name": "Taylor Morrison", "sector": "Homebuilding"},
    {"ticker": "SKYW", "name": "SkyWest", "sector": "Airlines"},
    {"ticker": "MRCY", "name": "Mercury Systems", "sector": "Aerospace and defense"},
    {"ticker": "QTWO", "name": "Q2 Holdings", "sector": "Financial technology"},
    {"ticker": "FOUR", "name": "Shift4 Payments", "sector": "Payments"},
    {"ticker": "PAYO", "name": "Payoneer", "sector": "Financial technology"},
    {"ticker": "TASK", "name": "TaskUs", "sector": "Business services"},
    {"ticker": "VRNS", "name": "Varonis Systems", "sector": "Cybersecurity"},
    {"ticker": "BOX", "name": "Box", "sector": "Enterprise software"},
    {"ticker": "SPSC", "name": "SPS Commerce", "sector": "Software"},
    {"ticker": "CWAN", "name": "Clearwater Analytics", "sector": "Financial software"},
    {"ticker": "PRVA", "name": "Privia Health", "sector": "Healthcare services"},
    {"ticker": "OPCH", "name": "Option Care Health", "sector": "Healthcare services"},
    {"ticker": "ENVA", "name": "Enova International", "sector": "Financial services"},
    {"ticker": "HLNE", "name": "Hamilton Lane", "sector": "Asset management"},
    {"ticker": "POWI", "name": "Power Integrations", "sector": "Semiconductors"},
    {"ticker": "AZZ", "name": "AZZ Inc.", "sector": "Industrials"},
]
DEFAULT_TICKERS = [company["ticker"] for company in COMPANIES]
COMPANY_BY_TICKER = {company["ticker"]: company for company in COMPANIES}
