import os

class Config:
    DATABASE = os.path.join(os.path.dirname(__file__), 'ledger.db')
    DEBUG = True
    SECRET_KEY = 'printledger-dev-secret-2024'
