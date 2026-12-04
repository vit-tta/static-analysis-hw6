from collections import deque
from threading import Lock
from typing import Optional

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse


class AccountManager:
    def __init__(
        self, serv: IAuthorizationSource, server_accounts_data: IAccountDataSource
    ):
        self.server_auth_data: Optional[IAuthorizationSource] = None
        self.server_accounts_data: Optional[IAccountDataSource] = None
        self.exceptions_list: deque[OperationException] = deque()
        self.accounts_lock = Lock()
        self.exceptions_lock = Lock()
        self.active_accounts: dict[str, Account] = {}
        self.init(serv, server_accounts_data)

    @staticmethod
    def get_encoded_password(password: Optional[str] = None) -> Optional[str]:
        return f"encoded_{password}" if password else None

    def init(self, auth_source: IAuthorizationSource, data_source: IAccountDataSource):
        if self.server_auth_data or self.server_accounts_data:
            raise OperationException(
                OperationResponse(OperationResponse.ALREADY_INITIATED)
            )
        if not auth_source or not data_source:
            raise OperationException(OperationResponse(OperationResponse.NULL_ARGUMENT))
        self.server_auth_data = auth_source
        self.server_accounts_data = data_source

    def _record(self, response: OperationResponse) -> None:
        self.register_exception(OperationException(response))

    def _finish_auth(
        self, login: str, response: OperationResponse
    ) -> Optional[Account]:
        if response.code == OperationResponse.SUCCEED and isinstance(
            response.body, Account
        ):
            self.active_accounts[login] = response.body
            return response.body
        self._record(response)
        return None

    def register(self, login: str, password: str) -> Optional[Account]:
        hashed = self.get_encoded_password(password)
        if not login or hashed is None:
            self._record(OperationResponse(OperationResponse.NULL_ARGUMENT))
            return None
        with self.accounts_lock:
            if login in self.active_accounts:
                self._record(OperationResponse(OperationResponse.ALREADY_INITIATED))
                return None
            return self._finish_auth(login, self.call_register(login, hashed))

    def login(self, login: str, password: str) -> Optional[Account]:
        hashed = self.get_encoded_password(password)
        if not login or hashed is None:
            self._record(OperationResponse(OperationResponse.NULL_ARGUMENT))
            return None
        with self.accounts_lock:
            active = self.active_accounts.get(login)
            if active is not None:
                self._record(
                    OperationResponse(
                        OperationResponse.ALREADY_LOGGED, active.active_session
                    )
                )
                return None
            return self._finish_auth(login, self.call_login(login, hashed))

    @staticmethod
    def _normalize(
        response: OperationResponse, allowed: tuple[int, ...]
    ) -> OperationResponse:
        if response.code in allowed:
            return response
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def _account_response(
        self, login: str, response: OperationResponse, allowed: tuple[int, ...]
    ) -> OperationResponse:
        if response.code == OperationResponse.SUCCEED:
            answer = response.body
            if isinstance(answer, int):
                account = Account(login)
                account.active_session = answer
                account.init_data_storage(self.server_accounts_data)
                return OperationResponse(OperationResponse.SUCCEED, account)
        return self._normalize(response, allowed)

    def call_register(self, login: str, password: str) -> OperationResponse:
        auth = self.server_auth_data
        if auth is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        return self._account_response(
            login,
            auth.register(login, password),
            (
                OperationResponse.CONNECTION_ERROR,
                OperationResponse.UNDEFINED_ERROR,
                OperationResponse.ALREADY_INITIATED,
                OperationResponse.ALREADY_LOGGED,
            ),
        )

    def call_login(self, login: str, password: str) -> OperationResponse:
        auth = self.server_auth_data
        if auth is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        return self._account_response(
            login,
            auth.login(login, password),
            (
                OperationResponse.CONNECTION_ERROR,
                OperationResponse.UNDEFINED_ERROR,
                OperationResponse.NO_USER_INCORRECT_PASSWORD,
                OperationResponse.ALREADY_LOGGED,
            ),
        )

    def call_logout(self, account: Account) -> OperationResponse:
        auth = self.server_auth_data
        if auth is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        session = account.get_active_session()
        if session is None:
            return OperationResponse(OperationResponse.NOT_LOGGED)
        return self._normalize(
            auth.logout(account.get_login(), session),
            (
                OperationResponse.SUCCEED,
                OperationResponse.CONNECTION_ERROR,
                OperationResponse.UNDEFINED_ERROR,
                OperationResponse.NOT_LOGGED,
                OperationResponse.INCORRECT_SESSION,
            ),
        )

    def logout(self, account: Account) -> bool:
        if not account or not account.get_login():
            self._record(OperationResponse(OperationResponse.NULL_ARGUMENT))
            return False
        with self.accounts_lock:
            active = self.active_accounts.get(account.get_login())
            if active is None:
                self._record(OperationResponse(OperationResponse.NOT_LOGGED))
                return False
            response = self.call_logout(active)
            if response.code == OperationResponse.SUCCEED:
                del self.active_accounts[account.get_login()]
                return True
            self._record(response)
        return False

    def register_exception(self, exception: OperationException) -> None:
        with self.exceptions_lock:
            self.exceptions_list.append(exception)

    def get_exceptions(self) -> list[OperationException]:
        with self.exceptions_lock:
            return list(self.exceptions_list)
