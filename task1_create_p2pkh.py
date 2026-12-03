import os
from bitcoin import SelectParams
from bitcoin.wallet import CBitcoinSecret, P2PKHBitcoinAddress

# Chuyển sang mạng Bitcoin Testnet trước khi tạo khóa/địa chỉ
SelectParams("testnet")

# 1. Tạo khóa riêng ngẫu nhiên 32 bytes
private_key = CBitcoinSecret.from_secret_bytes(os.urandom(32))

# 2. Suy ra khóa công khai và địa chỉ P2PKH
public_key = private_key.pub
address = P2PKHBitcoinAddress.from_pubkey(public_key)

print("Private Key (WIF):", str(private_key))
print("Public Key (hex):", public_key.hex())
print("P2PKH Testnet Address:", str(address))