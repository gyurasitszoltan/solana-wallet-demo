from fastapi import APIRouter, HTTPException, Query

from app.models.transaction import RecentTransaction
from app.services.cache import cache
from app.services.jupiter import KNOWN_TOKENS
from app.services.solana_rpc import solana_rpc

router = APIRouter()

LAMPORTS_PER_SOL = 1_000_000_000

SYSTEM_PROGRAM = "11111111111111111111111111111111"
TOKEN_PROGRAM = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
ASSOCIATED_TOKEN_PROGRAM = "ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL"

# Known DEX/swap program IDs
SWAP_PROGRAMS = {
    "JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4": "Jupiter v6",
    "JUP4Fb2cqiRUcaTHdrPC8h2gNsA2ETXiPDD33WcGuJB": "Jupiter v4",
    "675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8": "Raydium AMM",
    "CAMMCzo5YL8w4VFF8KVHrK22GGUsp5VTaW7grrKgrWqK": "Raydium CLMM",
    "whirLbMiicVdio4qvUfM5KAg6Ct8VwpYzGff3uctyCc": "Orca Whirlpool",
    "9W959DqEETiGZocYWCQPaJ6sBmUzgfxXfqGeTEdp3aQP": "Orca v2",
}


def _parse_transaction(tx_data: dict, block_time: int | None) -> RecentTransaction | None:
    """Parse a single transaction from getBlock response into a RecentTransaction."""
    tx = tx_data.get("transaction", {})
    meta = tx_data.get("meta")
    if not meta:
        return None

    signatures = tx.get("signatures", [])
    if not signatures:
        return None

    signature = signatures[0]
    success = meta.get("err") is None
    fee = meta.get("fee", 0)

    message = tx.get("message", {})
    instructions = message.get("instructions", [])
    account_keys = message.get("accountKeys", [])

    # Extract account addresses
    accounts = []
    for ak in account_keys:
        if isinstance(ak, str):
            accounts.append(ak)
        elif isinstance(ak, dict):
            accounts.append(ak.get("pubkey", ""))

    # Also check inner instructions for parsed data
    inner_instructions = meta.get("innerInstructions", []) or []
    all_instructions = list(instructions)
    for inner in inner_instructions:
        all_instructions.extend(inner.get("instructions", []))

    # Determine transaction type by analyzing instructions
    tx_type = "other"
    source = accounts[0] if accounts else None
    destination = None
    amount_sol = None
    token_mint = None
    token_symbol = None
    token_amount = None
    program = None

    # First pass: check if this is a swap by looking at top-level instructions
    is_swap = False
    for ix in instructions:
        program_id = ix.get("programId", "")
        if isinstance(program_id, dict):
            program_id = program_id.get("pubkey", "")
        if program_id in SWAP_PROGRAMS:
            is_swap = True
            tx_type = "swap"
            program = SWAP_PROGRAMS[program_id]
            break

    # Swap-specific fields
    input_token_mint = None
    input_token_symbol = None
    input_token_amount = None
    output_token_mint = None
    output_token_symbol = None
    output_token_amount = None

    if is_swap:
        # For swaps, parse inner instructions to find token transfers
        # The signer (first account) is the user performing the swap
        signer = accounts[0] if accounts else None
        source = signer

        # Collect all token transfers from inner instructions
        token_transfers = []
        for inner in inner_instructions:
            for inner_ix in inner.get("instructions", []):
                parsed = inner_ix.get("parsed")
                inner_pid = inner_ix.get("programId", "")
                if isinstance(inner_pid, dict):
                    inner_pid = inner_pid.get("pubkey", "")

                if inner_pid != TOKEN_PROGRAM or not isinstance(parsed, dict):
                    continue

                ix_type = parsed.get("type", "")
                if ix_type not in ("transfer", "transferChecked"):
                    continue

                info = parsed.get("info", {})
                authority = info.get("authority")
                mint = info.get("mint")
                amount = None

                token_amount_info = info.get("tokenAmount", {})
                if token_amount_info:
                    amount = token_amount_info.get("uiAmount")
                elif "amount" in info:
                    amount = float(info["amount"])

                token_transfers.append({
                    "authority": authority,
                    "source": info.get("source"),
                    "destination": info.get("destination"),
                    "mint": mint,
                    "amount": amount,
                })

        # Identify input (user sends tokens) and output (user receives tokens)
        # Input: transfer where authority == signer (user is sending)
        # Output: transfer where authority != signer (pool is sending to user)
        for tt in token_transfers:
            if tt["authority"] == signer and input_token_mint is None:
                input_token_mint = tt["mint"]
                input_token_amount = tt["amount"]
                if input_token_mint:
                    meta = KNOWN_TOKENS.get(input_token_mint)
                    input_token_symbol = meta["symbol"] if meta else None

        for tt in reversed(token_transfers):
            if tt["authority"] != signer and output_token_mint is None:
                output_token_mint = tt["mint"]
                output_token_amount = tt["amount"]
                destination = tt["destination"]
                if output_token_mint:
                    meta = KNOWN_TOKENS.get(output_token_mint)
                    output_token_symbol = meta["symbol"] if meta else None

    else:
        # Non-swap: parse normally for transfers
        for ix in all_instructions:
            parsed = ix.get("parsed")
            program_id = ix.get("programId", "")
            if isinstance(program_id, dict):
                program_id = program_id.get("pubkey", "")

            if not parsed or not isinstance(parsed, dict):
                continue

            ix_type = parsed.get("type", "")
            info = parsed.get("info", {})

            # SOL transfer
            if program_id == SYSTEM_PROGRAM and ix_type == "transfer":
                tx_type = "transfer"
                source = info.get("source")
                destination = info.get("destination")
                lamports = info.get("lamports", 0)
                amount_sol = lamports / LAMPORTS_PER_SOL
                break

            # SPL token transfer
            if program_id == TOKEN_PROGRAM and ix_type in (
                "transfer",
                "transferChecked",
            ):
                tx_type = "token_transfer"
                source = info.get("authority") or info.get("source")
                destination = info.get("destination")
                mint = info.get("mint")
                if mint:
                    token_mint = mint
                    meta_info = KNOWN_TOKENS.get(mint)
                    token_symbol = meta_info["symbol"] if meta_info else None

                token_amount_info = info.get("tokenAmount", {})
                if token_amount_info:
                    token_amount = token_amount_info.get("uiAmount")
                elif "amount" in info:
                    token_amount = float(info["amount"])
                break

    # Skip vote transactions (too noisy)
    vote_program = "Vote111111111111111111111111111111111111111"
    for ix in instructions:
        pid = ix.get("programId", "")
        if isinstance(pid, dict):
            pid = pid.get("pubkey", "")
        if pid == vote_program:
            return None

    return RecentTransaction(
        signature=signature,
        slot=0,  # filled by caller
        block_time=block_time,
        success=success,
        fee=fee,
        tx_type=tx_type,
        source=source,
        destination=destination,
        amount_sol=amount_sol,
        token_mint=token_mint,
        token_symbol=token_symbol,
        token_amount=token_amount,
        program=program,
        input_token_mint=input_token_mint,
        input_token_symbol=input_token_symbol,
        input_token_amount=input_token_amount,
        output_token_mint=output_token_mint,
        output_token_symbol=output_token_symbol,
        output_token_amount=output_token_amount,
    )


@router.get("/recent", response_model=list[RecentTransaction])
async def get_recent_transactions(
    tx_type: str | None = Query(
        default=None,
        description="Filter: transfer, token_transfer, swap, other",
    ),
    limit: int = Query(default=20, le=50),
):
    """Get recent transactions from the latest confirmed blocks."""
    cache_key = f"transactions:recent:{tx_type}:{limit}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    try:
        latest_slot = await solana_rpc.get_latest_slot()

        all_txs: list[RecentTransaction] = []
        slots_checked = 0
        max_slots = 5  # check up to 5 recent blocks

        while len(all_txs) < limit and slots_checked < max_slots:
            slot = latest_slot - slots_checked
            try:
                block = await solana_rpc.get_block(slot)
            except Exception:
                slots_checked += 1
                continue

            block_time = block.get("blockTime")
            transactions = block.get("transactions", [])

            for tx_data in transactions:
                parsed = _parse_transaction(tx_data, block_time)
                if parsed is None:
                    continue

                parsed.slot = slot

                if tx_type and parsed.tx_type != tx_type:
                    continue

                all_txs.append(parsed)

                if len(all_txs) >= limit:
                    break

            slots_checked += 1

        cache.set(cache_key, all_txs, ttl_seconds=5)
        return all_txs

    except Exception as e:
        raise HTTPException(
            status_code=502, detail=f"Failed to fetch transactions: {e}"
        )
