"""
Cryptographic utilities for secure vote encryption and decryption.
"""
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
import base64
import json
import os

class VoteCrypto:
    def __init__(self):
        """Initialize cryptographic components."""
        self.key = get_random_bytes(32)  # AES-256 key
    
    def encrypt_vote(self, vote_data):
        """
        Encrypt vote data using AES-GCM mode.
        Returns base64 encoded encrypted data and nonce.
        """
        # Convert vote data to JSON string
        vote_json = json.dumps(vote_data)
        
        # Generate a random nonce
        nonce = get_random_bytes(12)
        
        # Create cipher
        cipher = AES.new(self.key, AES.MODE_GCM, nonce=nonce)
        
        # Encrypt the data
        ciphertext, tag = cipher.encrypt_and_digest(vote_json.encode())
        
        # Combine and encode the encrypted data
        encrypted_data = {
            'nonce': base64.b64encode(nonce).decode('utf-8'),
            'ciphertext': base64.b64encode(ciphertext).decode('utf-8'),
            'tag': base64.b64encode(tag).decode('utf-8')
        }
        
        return encrypted_data

    def decrypt_vote(self, encrypted_data):
        """
        Decrypt vote data using AES-GCM mode.
        Takes base64 encoded encrypted data and returns original vote data.
        """
        try:
            # Decode the components
            nonce = base64.b64decode(encrypted_data['nonce'])
            ciphertext = base64.b64decode(encrypted_data['ciphertext'])
            tag = base64.b64decode(encrypted_data['tag'])
            
            # Create cipher
            cipher = AES.new(self.key, AES.MODE_GCM, nonce=nonce)
            
            # Decrypt the data
            vote_json = cipher.decrypt_and_verify(ciphertext, tag)
            
            return json.loads(vote_json.decode('utf-8'))
        except (ValueError, KeyError) as e:
            raise ValueError(f"Decryption failed: {str(e)}")