from datetime import datetime, timedelta

import jwt
import requests
from fastapi import HTTPException
from jwt import PyJWTError
from jwt.algorithms import RSAAlgorithm
from starlette import status
from starlette.responses import RedirectResponse

from app.core import app_settings
from app.models import User
from app.schemas import SignInRequest
from app.utils.exceptions import UnMatchedPasswordException

AUTH0_DOMAIN = app_settings.auth.auth0_domain
API_AUDIENCE = app_settings.auth.auth0_audience
ALGORITHM = app_settings.auth.algorithm


class AuthService:
    async def get_public_key(self, kid):
        jwks = requests.get(f"{AUTH0_DOMAIN}/.well-known/jwks.json").json()
        for key in jwks["keys"]:
            if key["kid"] == kid:
                return RSAAlgorithm.from_jwk(key)
        raise Exception("Public key not found")

    async def verify_auth0_token(self, token):
        unverified_header = jwt.get_unverified_header(token)
        kid = unverified_header["kid"]

        public_key = await self.get_public_key(kid)
        decoded = jwt.decode(
            token,
            public_key,
            algorithms=[app_settings.auth.algorithm],
            audience=f"{app_settings.auth.auth0_client_id}",
        )
        return decoded

    async def verify_token(self, token):
        try:
            payload = jwt.decode(
                token.credentials,
                app_settings.auth.secret_key,
                algorithms="HS256",
            )
            user_email = payload.get("sub:")
            if user_email is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid token"
                )
        except PyJWTError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid token"
            )
        return user_email

    async def create_access_token(self, data: dict):
        to_encode = data.copy()
        expire = datetime.now() + timedelta(
            minutes=app_settings.auth.access_token_expire_minutes
        )
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(
            to_encode,
            app_settings.auth.secret_key,
            algorithm="HS256",
        )
        return encoded_jwt

    async def get_access_token_for_request(self, data: SignInRequest, user_service):
        user = await user_service.get_user_by_field(
            field="email", value=str(data.email)
        )
        if not await user_service.check_password(user.id, data.password):
            raise UnMatchedPasswordException
        access_token = await self.create_access_token(data={"sub:": user.email})
        return {"access_token": access_token}

    async def get_auth_code(self):
        return RedirectResponse(
            f"{app_settings.auth.auth0_domain}/authorize"
            "?response_type=code"
            f"&client_id={app_settings.auth.auth0_client_id}"
            f"&redirect_uri=http://localhost:8000/auth/api/token"
            f"&audience={app_settings.auth.auth0_audience}"
            "&scope=openid profile email"
        )

    async def get_auth0_token(self, code: str, user_service):
        payload = (
            "grant_type=authorization_code"
            f"&client_id={app_settings.auth.auth0_client_id}"
            f"&client_secret={app_settings.auth.auth0_client_secret}"
            f"&code={code}"
            f"&redirect_uri=http://localhost:8000/auth/api/token"
        )
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
        }
        response = requests.post(
            f"{app_settings.auth.auth0_domain}/oauth/token",
            data=payload,
            headers=headers,
        ).json()
        user_info = await self.verify_auth0_token(response["id_token"])
        user = User(
            first_name=user_info.get("given_name"),
            last_name=user_info.get("family_name") or user_info.get("nickname"),
            email=user_info.get("email"),
            auth0id=user_info.get("sub"),
        )
        _user = await user_service.create_user_auth0(user)
        return {
            "access_token": response["access_token"],
        }
