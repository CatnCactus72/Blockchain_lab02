# Code dưới đây tạo 2 tài khoản mới, code hiện tại tận dụng 2 tài khoản đã có
# import os
# from bitcoin import SelectParams
# from bitcoin.core.script import CScript, OP_2, OP_CHECKMULTISIG
# from bitcoin.wallet import CBitcoinSecret, P2SHBitcoinAddress

# SelectParams("testnet")

# # 1. Tạo hai khóa riêng ngẫu nhiên 32 bytes
# private_key1 = CBitcoinSecret.from_secret_bytes(os.urandom(32))
# private_key2 = CBitcoinSecret.from_secret_bytes(os.urandom(32))

# # 2. Suy ra hai khóa công khai
# public_key1 = private_key1.pub
# public_key2 = private_key2.pub

# # 3. Tạo redeem script dạng 2-of-2 multisig
# redeem_script = CScript([OP_2, public_key1, public_key2, OP_2, OP_CHECKMULTISIG])

# # 4. Sinh địa chỉ P2SH từ redeem_script
# multisig_address = P2SHBitcoinAddress.from_redeemScript(redeem_script)

# print("Private Key 1 (WIF):", str(private_key1))
# print("Private Key 2 (WIF):", str(private_key2))
# print("Public Key 1 (hex):", public_key1.hex())
# print("Public Key 2 (hex):", public_key2.hex())
# print("Redeem Script (hex):", redeem_script.hex())
# print("Multisig P2SH Address:", str(multisig_address))

from bitcoin import SelectParams
from bitcoin.core.script import CScript, OP_2, OP_CHECKMULTISIG
from bitcoin.wallet import CBitcoinSecret, P2SHBitcoinAddress

# 1. Chọn mạng Bitcoin Testnet
SelectParams("testnet")

# 2. Tái sử dụng 2 khóa riêng (WIF) đã tạo ở Task 1 (giữ bí mật, không đưa lên báo cáo/git)
privkey1_wif = "cN1N7BpBiacnZ4Kh3kmPe37spd4sthnrwNwEzoMdb4tHkCbmkBr5"
privkey2_wif = "cPhLbbm9rq1jUyKsVmmeEJEfNS6CxxteNFtBM2xRnf4sHtszwVL2"

private_key1 = CBitcoinSecret(privkey1_wif)
private_key2 = CBitcoinSecret(privkey2_wif)

# 3. Suy ra 2 khóa công khai
public_key1 = private_key1.pub
public_key2 = private_key2.pub

# 4. Tạo redeem_script dạng 2-of-2 multisig và sinh địa chỉ P2SH
redeem_script = CScript([OP_2, public_key1, public_key2, OP_2, OP_CHECKMULTISIG])
multisig_address = P2SHBitcoinAddress.from_redeemScript(redeem_script)

print("Public Key 1 (hex):", public_key1.hex())
print("Public Key 2 (hex):", public_key2.hex())
print("Redeem Script (hex):", redeem_script.hex())
print("Multisig P2SH Address:", str(multisig_address))