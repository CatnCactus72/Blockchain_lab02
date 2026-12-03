import requests
from bitcoin import SelectParams
from bitcoin.core import CMutableTransaction, CMutableTxIn, CMutableTxOut, COutPoint, b2x, lx
from bitcoin.core.script import (
    CScript,
    OP_2,
    OP_CHECKMULTISIG,
    SIGHASH_ALL,
    SignatureHash,
)
from bitcoin.core.scripteval import SCRIPT_VERIFY_P2SH, VerifyScript
from bitcoin.wallet import CBitcoinSecret, P2PKHBitcoinAddress, P2SHBitcoinAddress

# 1. Chọn mạng Bitcoin Testnet
SelectParams("testnet")

# 2. Khai báo 2 khóa riêng từ Task 1 và thông tin UTXO tại địa chỉ Multisig P2SH
privkey1_wif = "cN1N7BpBiacnZ4Kh3kmPe37spd4sthnrwNwEzoMdb4tHkCbmkBr5"
privkey2_wif = "cPhLbbm9rq1jUyKsVmmeEJEfNS6CxxteNFtBM2xRnf4sHtszwVL2"

multisig_txid_hex = "dd75f8ff04ab2fe0647de2998a9fbde8036fb576c27a2103ca525e23da85af7f"
multisig_output_index = 0
multisig_utxo_value = 100000          # Giá trị UTXO tại địa chỉ multisig (satoshis)

destination_addr_str = "mucYuBqXce1DGP6rZgVpKaGtoBvkdTv1s3"
amount_to_send = 98765

if amount_to_send <= 0 or amount_to_send >= multisig_utxo_value:
    raise ValueError("amount_to_send phải lớn hơn 0 và nhỏ hơn multisig_utxo_value.")

private_key1 = CBitcoinSecret(privkey1_wif)
private_key2 = CBitcoinSecret(privkey2_wif)
public_key1 = private_key1.pub
public_key2 = private_key2.pub

# Xây dựng lại redeem_script và địa chỉ P2SH để đối chiếu
redeem_script = CScript([OP_2, public_key1, public_key2, OP_2, OP_CHECKMULTISIG])
multisig_address = P2SHBitcoinAddress.from_redeemScript(redeem_script)
p2sh_scriptPubKey = multisig_address.to_scriptPubKey()

# Hỗ trợ địa chỉ nhận dạng P2PKH hoặc P2SH
if destination_addr_str.startswith("2"):
    dest_scriptPubKey = P2SHBitcoinAddress(destination_addr_str).to_scriptPubKey()
else:
    dest_scriptPubKey = P2PKHBitcoinAddress(destination_addr_str).to_scriptPubKey()

# 3. Tạo TxIn trỏ tới UTXO của địa chỉ Multisig và TxOut đích
txin = CMutableTxIn(COutPoint(lx(multisig_txid_hex), multisig_output_index))
txout = CMutableTxOut(amount_to_send, dest_scriptPubKey)
tx = CMutableTransaction([txin], [txout])

# 4. Ký giao dịch bằng CẢ HAI khóa riêng theo sighash của redeem_script
sighash = SignatureHash(redeem_script, tx, 0, SIGHASH_ALL)
sig1 = private_key1.sign(sighash) + bytes([SIGHASH_ALL])
sig2 = private_key2.sign(sighash) + bytes([SIGHASH_ALL])

# scriptSig cho P2SH 2-of-2 multisig: [OP_0, sig1, sig2, redeem_script]
txin.scriptSig = CScript([b"", sig1, sig2, redeem_script])

# Xác thực cục bộ (bắt buộc bật SCRIPT_VERIFY_P2SH)
VerifyScript(txin.scriptSig, p2sh_scriptPubKey, tx, 0, (SCRIPT_VERIFY_P2SH,))

raw_tx_hex = b2x(tx.serialize())
print("Multisig P2SH Address:", str(multisig_address))
print("Destination address:", destination_addr_str)
print("Fee (satoshis):", multisig_utxo_value - amount_to_send)
print("Raw TX Hex:\n", raw_tx_hex)


def broadcast_testnet4_tx(hex_str: str):
    url = "https://mempool.space/testnet4/api/tx"
    resp = requests.post(url, data=hex_str, timeout=20)
    if resp.status_code == 200:
        print("Broadcast thành công. New TXID:", resp.text)
    else:
        print("Broadcast lỗi:", resp.status_code, resp.text)


# Bỏ comment dòng dưới khi đã kiểm tra kỹ và muốn phát giao dịch thật lên Testnet4:
broadcast_testnet4_tx(raw_tx_hex)