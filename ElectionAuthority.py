from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
from Crypto.Signature import pkcs1_15
from Crypto.Hash import SHA256
import json
from Voter import Voter
import base64

class ElectionAuthority:
    def __init__(self):
        self.key = RSA.generate(2048)
        self.public_key = self.key.publickey()
        self.votes = []
        self.registered_voters = set()
        self.unrecognized_voters = []
        self.voted_keys = set()

    def encrypt_vote(self, vote_data):
        cipher = PKCS1_OAEP.new(self.public_key)
        return cipher.encrypt(vote_data.encode())

    def decrypt_vote(self, encrypted_vote):
        cipher = PKCS1_OAEP.new(self.key)
        return cipher.decrypt(encrypted_vote).decode()

    def verify_vote(self, voter_pub_key, vote_data, signature):
        h = SHA256.new(vote_data.encode())
        try:
            pkcs1_15.new(voter_pub_key).verify(h, signature)
            return True
        except (ValueError, TypeError):
            return False

    def cast_vote(self, voter, vote_choice):
        key_bytes = voter.public_key.export_key()

        # If the voter's public key is not registered, record as unrecognized (fake) and reject
        if key_bytes not in self.registered_voters:
            try:
                self.unrecognized_voters.append({
                    "name": voter.name,
                    "vote_choice": vote_choice,
                    "pub_key": key_bytes,
                })
            except Exception:
                # best-effort: if storing fails, still reject the vote
                pass
            return False

        # Prevent double voting
        if key_bytes in self.voted_keys:
            return False

        vote_data = json.dumps({"voter": voter.name, "vote": vote_choice})
        signature = voter.sign_vote(vote_data)

        # Verify the signature before accepting the vote
        if not self.verify_vote(voter.public_key, vote_data, signature):
            return False

        encrypted_vote = self.encrypt_vote(vote_data)
        self.votes.append((encrypted_vote, voter.public_key, signature))
        self.voted_keys.add(key_bytes)
        return True

    def tally_votes(self):
        results = {}
        for encrypted_vote, pub_key, signature in self.votes:
            vote_data = self.decrypt_vote(encrypted_vote)
            if self.verify_vote(pub_key, vote_data, signature):
                vote = json.loads(vote_data)["vote"]
                results[vote] = results.get(vote, 0) + 1
        return results

    def register_voter(self, voter):
        # Register the voter's public key
        self.registered_voters.add(voter.public_key.export_key())

    def get_vote_debug_info(self, index=0):
        if index < 0 or index >= len(self.votes):
            return None

        encrypted_vote, pub_key, signature = self.votes[index]
        decrypted = self.decrypt_vote(encrypted_vote)
        vote_hash = SHA256.new(decrypted.encode()).hexdigest()

        return {
            "decrypted_vote": decrypted,
            "encrypted_base64": base64.b64encode(encrypted_vote).decode(),
            "signature_hex": signature.hex(),
            "vote_hash_hex": vote_hash,
            "voter_pub_pem": pub_key.export_key().decode(),
        }
