"""
Vote management system for storing and counting votes.
"""
import json
import os
from crypto_utils import VoteCrypto

class VoteManager:
    def __init__(self):
        """Initialize vote manager with crypto system."""
        self.crypto = VoteCrypto()
        self.votes = []
        self.candidates = ["Candidate A", "Candidate B", "Candidate C"]
        self.voters = set()  # Keep track of who has voted (using voter IDs)
    
    def cast_vote(self, voter_id, candidate):
        """
        Cast an encrypted vote for a candidate.
        Returns True if successful, False if voter has already voted.
        """
        if voter_id in self.voters:
            return False
        
        # Create vote data
        vote_data = {
            'candidate': candidate,
            'voter_id': voter_id  # This will be encrypted
        }
        
        # Encrypt the vote
        encrypted_vote = self.crypto.encrypt_vote(vote_data)
        
        # Store the encrypted vote
        self.votes.append(encrypted_vote)
        self.voters.add(voter_id)
        
        return True
    
    def count_votes(self):
        """
        Count all votes and return results.
        Returns a dictionary with candidate vote counts.
        """
        results = {candidate: 0 for candidate in self.candidates}
        
        for encrypted_vote in self.votes:
            try:
                vote_data = self.crypto.decrypt_vote(encrypted_vote)
                candidate = vote_data['candidate']
                if candidate in results:
                    results[candidate] += 1
            except ValueError:
                continue  # Skip invalid votes
        
        return results
    
    def get_total_votes(self):
        """Return the total number of votes cast."""
        return len(self.votes)
    
    def save_votes(self, filename="votes.json"):
        """Save encrypted votes to a file."""
        with open(filename, 'w') as f:
            json.dump(self.votes, f)
    
    def load_votes(self, filename="votes.json"):
        """Load encrypted votes from a file."""
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                self.votes = json.load(f)