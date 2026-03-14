from fastapi import APIRouter, HTTPException

from app.models.network import (
    EpochInfo,
    NetworkStats,
    ValidatorInfo,
    ValidatorSummary,
)
from app.services.cache import cache
from app.services.coingecko import coingecko_service
from app.services.solana_rpc import solana_rpc

router = APIRouter()

LAMPORTS_PER_SOL = 1_000_000_000


@router.get("/stats", response_model=NetworkStats)
async def get_network_stats():
    cached = cache.get("network:stats")
    if cached is not None:
        return cached

    try:
        epoch_data, slot, perf_samples, vote_accounts, sol_price = (
            await solana_rpc.get_epoch_info(),
            await solana_rpc.get_slot(),
            await solana_rpc.get_recent_performance_samples(1),
            await solana_rpc.get_vote_accounts(),
            await coingecko_service.get_sol_price(),
        )

        tps = 0.0
        non_vote_tps = 0.0
        if perf_samples:
            sample = perf_samples[0]
            period = sample.get("samplePeriodSecs", 60)
            tps = sample.get("numTransactions", 0) / period
            non_vote_tps = sample.get("numNonVoteTransactions", 0) / period

        epoch_info = EpochInfo(
            epoch=epoch_data["epoch"],
            slot_index=epoch_data["slotIndex"],
            slots_in_epoch=epoch_data["slotsInEpoch"],
            absolute_slot=epoch_data["absoluteSlot"],
            epoch_progress_percent=round(
                epoch_data["slotIndex"] / epoch_data["slotsInEpoch"] * 100, 2
            ),
        )

        active_validators = len(vote_accounts.get("current", []))

        result = NetworkStats(
            current_slot=slot,
            tps=round(tps, 1),
            non_vote_tps=round(non_vote_tps, 1),
            epoch=epoch_info,
            sol_price_usd=sol_price.get("usd") if sol_price else None,
            sol_price_change_24h=sol_price.get("usd_24h_change")
            if sol_price
            else None,
            active_validators=active_validators,
        )
        cache.set("network:stats", result, ttl_seconds=10)
        return result
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Solana RPC error: {e}")


@router.get("/validators", response_model=ValidatorSummary)
async def get_validators():
    cached = cache.get("network:validators")
    if cached is not None:
        return cached

    try:
        vote_accounts = await solana_rpc.get_vote_accounts()
        current = vote_accounts.get("current", [])
        delinquent = vote_accounts.get("delinquent", [])

        total_stake = sum(v.get("activatedStake", 0) for v in current)

        sorted_validators = sorted(
            current, key=lambda v: v.get("activatedStake", 0), reverse=True
        )[:10]

        top_validators = [
            ValidatorInfo(
                vote_pubkey=v["votePubkey"],
                node_pubkey=v["nodePubkey"],
                activated_stake=round(
                    v.get("activatedStake", 0) / LAMPORTS_PER_SOL, 2
                ),
                commission=v.get("commission", 0),
                last_vote=v.get("lastVote", 0),
            )
            for v in sorted_validators
        ]

        result = ValidatorSummary(
            active_count=len(current),
            delinquent_count=len(delinquent),
            total_stake_sol=round(total_stake / LAMPORTS_PER_SOL, 2),
            top_validators=top_validators,
        )
        cache.set("network:validators", result, ttl_seconds=120)
        return result
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Solana RPC error: {e}")
