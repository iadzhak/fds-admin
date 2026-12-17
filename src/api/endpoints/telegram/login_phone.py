from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from telethon import errors

from src.core import const, get_logger
from src.core.types import E164Phone
from src.deps import TelegramDep

from .common import login_step

router = APIRouter()
logger = get_logger('telegram')


class PhoneLoginIn(BaseModel):
    phone: E164Phone


class CodeLoginIn(PhoneLoginIn):
    phone_code_hash: str = Field(min_length=1)
    code: str = Field(pattern=r'^[0-9]+$')


class PasswordLoginIn(BaseModel):
    password: str = Field(min_length=1)


@router.post('/login/phone')
async def login_phone(tg: TelegramDep, data: PhoneLoginIn):
    async with login_step(tg):
        try:
            sent = await tg.send_code_request(data.phone)
        except (errors.PhoneNumberInvalidError, errors.PhoneNumberBannedError) as exc:
            raise HTTPException(
                400,
                {
                    'message': 'Вход с этим номером недоступен.',
                    'next_step': 'enter_phone',
                },
            ) from exc
        return {
            'next_step': const.TG_LOGIN_ENTER_CODE,
            'phone_code_hash': sent.phone_code_hash,
        }


@router.post('/login/code')
async def login_code(tg: TelegramDep, data: CodeLoginIn):
    async with login_step(tg):
        try:
            me = await tg.sign_in(
                phone=data.phone,
                code=data.code,
                phone_code_hash=data.phone_code_hash,
            )
        except errors.SessionPasswordNeededError:
            return {'next_step': const.TG_LOGIN_ENTER_PASSWORD}
        except errors.PhoneCodeInvalidError as exc:
            raise HTTPException(
                400,
                {'message': 'Неверный код.', 'next_step': const.TG_LOGIN_ENTER_CODE},
            ) from exc
        except (errors.PhoneCodeExpiredError, errors.PhoneNumberUnoccupiedError) as exc:
            raise HTTPException(
                400,
                {
                    'message': 'Код истёк или номер не зарегистрирован.',
                    'next_step': 'enter_phone',
                },
            ) from exc
        logger.info('Telegram подключен. ID аккаунта: %s', me.id)
        return {'next_step': None}


@router.post('/login/password')
async def login_password(tg: TelegramDep, data: PasswordLoginIn):
    async with login_step(tg):
        try:
            me = await tg.sign_in(password=data.password)
        except errors.PasswordHashInvalidError as exc:
            raise HTTPException(
                400,
                {
                    'message': 'Неверный пароль.',
                    'next_step': const.TG_LOGIN_ENTER_PASSWORD,
                },
            ) from exc
        logger.info('Telegram подключен. ID аккаунта: %s', me.id)
        return {'next_step': None}
