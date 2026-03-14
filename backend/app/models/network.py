from pydantic import BaseModel


class EpochInfo(BaseModel):
    epoch: int
    slot_index: int
    slots_in_epoch: int
    absolute_slot: int
    epoch_progress_percent: float


class NetworkStats(BaseModel):
    current_slot: int
    tps: float
    non_vote_tps: float
    epoch: EpochInfo
    sol_price_usd: float | None
    sol_price_change_24h: float | None
    active_validators: int


class ValidatorInfo(BaseModel):
    vote_pubkey: str
    node_pubkey: str
    activated_stake: float
    commission: int
    last_vote: int


class ValidatorSummary(BaseModel):
    active_count: int
    delinquent_count: int
    total_stake_sol: float
    top_validators: list[ValidatorInfo]
