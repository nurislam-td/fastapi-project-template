# ruff: noqa: PT009

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4

import jwt
import pytest

from shared.features.auth.application.dto.jwt import UserPayload
from shared.features.auth.application.ports.jwt import InvalidTokenError
from shared.features.auth.infrastructure.adapters.jwt import JwtService


class JwtServiceTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        key_path = Path(self.temporary_directory.name) / "key.pem"
        key_path.write_text("key")
        self.service = JwtService(
            jwt_alg="HS256",
            access_private_path=key_path,
            access_public_path=key_path,
            access_token_expire=60,
            refresh_private_path=key_path,
            refresh_public_path=key_path,
            refresh_token_expire=120,
        )

    def test_decodes_typed_user_payload(self) -> None:
        user_id = uuid4()

        with patch(
            "shared.features.auth.infrastructure.adapters.jwt.jwt.decode",
            return_value={"user_id": str(user_id)},
        ):
            payload = self.service.decode_access("access-token")

        self.assertEqual(payload, UserPayload(user_id=user_id))

    def test_rejects_payload_without_valid_user_id(self) -> None:
        with (
            patch(
                "shared.features.auth.infrastructure.adapters.jwt.jwt.decode",
                return_value={"user_id": "not-a-uuid"},
            ),
            pytest.raises(InvalidTokenError),
        ):
            self.service.decode_access("access-token")

    def test_maps_jwt_library_error_to_port_error(self) -> None:
        with (
            patch(
                "shared.features.auth.infrastructure.adapters.jwt.jwt.decode",
                side_effect=jwt.InvalidTokenError,
            ),
            pytest.raises(InvalidTokenError),
        ):
            self.service.decode_access("invalid-token")
