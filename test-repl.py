from binance.client import Client

client = Client(
    api_key="Lg5wClXBe91LNXrjWC80tQunnrHIyfPkpYpAQv5Yzf4NtbplmInREmutluzimV1f",
    api_secret="0jIKlgSsbUJZfrXvRSURb4VGbz4BNdj9GZ490NYF8yAivjrEg1oIOVJTA8oOoWVy",
    testnet=True
)

# Override base URL to Futures Testnet specifically
client.FUTURES_URL = "https://testnet.binancefuture.com/fapi"

info = client.futures_account_balance()
print(info)