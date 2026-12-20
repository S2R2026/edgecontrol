"""Opérations cryptographiques effectuées par la SVM (section 3.2).

- génération d'une paire de clés Ed25519 liée à l'identité (Idp) du plant ;
- chiffrement au repos de la clé privée (Fernet, clé dérivée de SECRET_KEY) ;
- signature / vérification des commandes σ envoyées aux actionneurs.
"""
import base64
import hashlib

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


def _fernet(secret):
    key = base64.urlsafe_b64encode(hashlib.sha256(("svm:" + secret).encode()).digest())
    return Fernet(key)


def generate_keypair():
    priv = Ed25519PrivateKey.generate()
    priv_pem = priv.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
    ).decode()
    pub_pem = priv.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode()
    return priv_pem, pub_pem


def encrypt(secret, text):
    return _fernet(secret).encrypt(text.encode()).decode()


def decrypt(secret, token):
    return _fernet(secret).decrypt(token.encode()).decode()


def sign(priv_pem, message: bytes) -> str:
    priv = serialization.load_pem_private_key(priv_pem.encode(), password=None)
    return base64.b64encode(priv.sign(message)).decode()


def verify(pub_pem, message: bytes, signature_b64: str) -> bool:
    pub = serialization.load_pem_public_key(pub_pem.encode())
    assert isinstance(pub, Ed25519PublicKey)
    try:
        pub.verify(base64.b64decode(signature_b64), message)
        return True
    except Exception:
        return False
