from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login: str):
        self.storage: Optional[IAccountDataSource] = None
        self.login = login
        self.active_session: Optional[int] = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    @staticmethod
    def _normalize(
        response: OperationResponse,
        plain_codes: tuple[int, ...],
        money_codes: tuple[int, ...],
    ) -> OperationResponse:
        if response.code in plain_codes:
            return OperationResponse(response.code)
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        if response.code in money_codes and isinstance(response.body, float):
            return OperationResponse(response.code, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def withdraw(self, amount: float) -> OperationResponse:
        storage, session = self.storage, self.active_session
        if storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = storage.withdraw(self.login, session, amount)
        return self._normalize(
            response,
            (
                OperationResponse.CONNECTION_ERROR,
                OperationResponse.INCORRECT_SESSION,
                OperationResponse.NOT_LOGGED,
            ),
            (OperationResponse.NO_MONEY, OperationResponse.SUCCEED),
        )

    def deposit(self, amount: float) -> OperationResponse:
        storage, session = self.storage, self.active_session
        if storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = storage.deposit(self.login, session, amount)
        return self._normalize(
            response,
            (OperationResponse.CONNECTION_ERROR, OperationResponse.NOT_LOGGED),
            (OperationResponse.SUCCEED,),
        )

    def get_balance(self) -> OperationResponse:
        storage, session = self.storage, self.active_session
        if storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = storage.get_balance(self.login, session)
        return self._normalize(
            response,
            (
                OperationResponse.CONNECTION_ERROR,
                OperationResponse.NOT_LOGGED,
                OperationResponse.INCORRECT_SESSION,
            ),
            (OperationResponse.SUCCEED,),
        )

    def init_data_storage(self, accounts_data: Optional[IAccountDataSource]) -> None:
        self.storage = accounts_data
