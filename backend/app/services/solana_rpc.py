import httpx

from app.config import settings

SPL_TOKEN_PROGRAM_ID = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"


class SolanaRPC:
    def __init__(self):
        self.rpc_url = settings.solana_rpc_url
        self.client = httpx.AsyncClient(timeout=10.0)

    async def _rpc_request(self, method: str, params: list) -> dict:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params,
        }
        response = await self.client.post(self.rpc_url, json=payload)
        data = response.json()
        if "error" in data:
            raise Exception(f"RPC Error: {data['error']}")
        return data["result"]

    async def get_balance(self, address: str) -> dict:
        return await self._rpc_request(
            "getBalance", [address, {"commitment": "confirmed"}]
        )

    async def get_epoch_info(self) -> dict:
        return await self._rpc_request("getEpochInfo", [])

    async def get_slot(self) -> int:
        return await self._rpc_request("getSlot", [])

    async def get_recent_performance_samples(self, limit: int = 1) -> list:
        return await self._rpc_request("getRecentPerformanceSamples", [limit])

    async def get_vote_accounts(self) -> dict:
        return await self._rpc_request("getVoteAccounts", [])

    async def get_token_accounts_by_owner(self, address: str) -> dict:
        return await self._rpc_request(
            "getTokenAccountsByOwner",
            [
                address,
                {"programId": SPL_TOKEN_PROGRAM_ID},
                {"encoding": "jsonParsed"},
            ],
        )

    async def get_signatures_for_address(
        self, address: str, limit: int = 20
    ) -> list:
        return await self._rpc_request(
            "getSignaturesForAddress", [address, {"limit": limit}]
        )

    async def get_token_supply(self, mint: str) -> dict:
        return await self._rpc_request("getTokenSupply", [mint])

    async def get_token_largest_accounts(self, mint: str) -> dict:
        return await self._rpc_request("getTokenLargestAccounts", [mint])

    async def get_block(self, slot: int) -> dict:
        return await self._rpc_request(
            "getBlock",
            [
                slot,
                {
                    "encoding": "jsonParsed",
                    "transactionDetails": "full",
                    "commitment": "confirmed",
                    "maxSupportedTransactionVersion": 0,
                },
            ],
        )

    async def get_latest_slot(self) -> int:
        return await self._rpc_request(
            "getSlot", [{"commitment": "confirmed"}]
        )


solana_rpc = SolanaRPC()
