import requests
from bitcoin import SelectParams
from bitcoin.core import (
    CMutableTransaction,
    CMutableTxIn,
    CMutableTxOut,
    COutPoint,
    Hash160,
    b2x,
    lx,
)
from bitcoin.core.script import (
    CScript,
    OP_CHECKSIG,
    OP_DUP,
    OP_EQUALVERIFY,
    OP_HASH160,
    SIGHASH_ALL,
    SignatureHash,
)
from bitcoin.core.scripteval import SCRIPT_VERIFY_P2SH, VerifyScript
from bitcoin.wallet import CBitcoinSecret, P2PKHBitcoinAddress, P2SHBitcoinAddress

SelectParams("testnet")

privkey_wif = "cN1N7BpBiacnZ4Kh3kmPe37spd4sthnrwNwEzoMdb4tHkCbmkBr5"  # Giữ bí mật


# Danh sách các UTXO chưa tiêu của địa chỉ 1 (lấy từ /utxo trên mempool.space/testnet4)
utxos = [
    {
        "txid":"6f5a970540b18c32493fd203279bdeb5e1d523228a4742d36c70584db3658f32",
        "vout":2,
        "value":65000
    },
    {
        "txid":"f10f09e020b8ee11bea9accc1eea2f6ac2be7d555f7584e48bbd308d94928c12",
        "vout":1,
        "value":66000
    }
]

destination_addr_str = "2N9eis6hizKTBVHajr6hVrToZtMebWNc7HQ"   
amount_to_send = 100000            # Số satoshis muốn chuyển vào
fee_satoshis = 5000                # Phí giao dịch dự kiến

total_in = sum(u["value"] for u in utxos)
change_amount = total_in - amount_to_send - fee_satoshis

if change_amount < 0:
    raise ValueError(
        f"Không đủ tiền: tổng input={total_in}, cần gửi={amount_to_send} + phí={fee_satoshis}"
    )

private_key = CBitcoinSecret(privkey_wif)
public_key = private_key.pub
source_address = P2PKHBitcoinAddress.from_pubkey(public_key)

# Tạo các TxIn
txins = [CMutableTxIn(COutPoint(lx(u["txid"]), u["vout"])) for u in utxos]

# Tạo TxOut tới địa chỉ đích (hỗ trợ cả P2SH bắt đầu bằng '2' và P2PKH)
if destination_addr_str.startswith("2"):
    dest_scriptPubKey = P2SHBitcoinAddress(destination_addr_str).to_scriptPubKey()
else:
    dest_scriptPubKey = P2PKHBitcoinAddress(destination_addr_str).to_scriptPubKey()

txouts = [CMutableTxOut(amount_to_send, dest_scriptPubKey)]

# Nếu còn tiền thối (và lớn hơn ngưỡng dust, ví dụ > 546 sats), gửi trả về địa chỉ nguồn
if change_amount > 546:
    txouts.append(CMutableTxOut(change_amount, source_address.to_scriptPubKey()))
else:
    fee_satoshis = total_in - amount_to_send

tx = CMutableTransaction(txins, txouts)
prev_scriptPubKey = CScript([
    OP_DUP,
    OP_HASH160,
    Hash160(public_key),
    OP_EQUALVERIFY,
    OP_CHECKSIG,
])

# Ký từng input riêng biệt
for idx in range(len(txins)):
    sighash = SignatureHash(prev_scriptPubKey, tx, idx, SIGHASH_ALL)
    sig = private_key.sign(sighash) + bytes([SIGHASH_ALL])
    txins[idx].scriptSig = CScript([sig, public_key])
    VerifyScript(txins[idx].scriptSig, prev_scriptPubKey, tx, idx, (SCRIPT_VERIFY_P2SH,))

raw_tx_hex = b2x(tx.serialize())
print("From (P2PKH):", str(source_address))
print("To (P2PKH):", str(P2PKHBitcoinAddress(destination_addr_str)))
print("Total Input (sats):", total_in)
print("Sent to destination (sats):", amount_to_send)
print("Change back (sats):", change_amount if change_amount > 546 else 0)
print("Raw TX Hex:\n", raw_tx_hex)


def broadcast_testnet4_tx(hex_str: str):
    url = "https://mempool.space/testnet4/api/tx"
    resp = requests.post(url, data=hex_str, timeout=20)
    if resp.status_code == 200:
        print("Broadcast thành công. New TXID:", resp.text)
    else:
        print("Broadcast lỗi:", resp.status_code, resp.text)


# Bỏ comment khi sẵn sàng phát giao dịch lên Testnet4:
broadcast_testnet4_tx(raw_tx_hex)