from pwdlib import PasswordHash


class HashUtil:
    password_hash = PasswordHash.recommended()

    @staticmethod
    def verify_password(plain_password, hashed_password):
        return HashUtil.password_hash.verify(plain_password, hashed_password)

    @staticmethod
    def get_hashed_password(password):
        return HashUtil.password_hash.hash(password)

    @staticmethod
    def get_password_context():
        return HashUtil.password_hash
