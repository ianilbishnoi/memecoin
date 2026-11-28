from pathlib import Path
import json
from solders.keypair import Keypair

ROOT = Path(__file__).resolve().parents[1]

def create_wallet():
    data_dir = ROOT / "data"
    data_dir.mkdir(exist_ok=True)
    path = data_dir / "wallet.json"
    if path.exists():
        raise FileExistsError(
            f"{path} already exists. Refusing to overwrite an existing wallet."
        )
    keypair = Keypair()
    # Solana CLI-compatible byte array. This is a plaintext private key file.
    path.write_text(json.dumps(list(bytes(keypair))), encoding="utf-8")
    try:
        path.chmod(0o600)
    except OSError:
        pass
    return str(path), str(keypair.pubkey())
