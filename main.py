import random
import threading

from ElectionAuthority import ElectionAuthority
from gui import UserGui
from Voter import Voter


def submit_user_vote(vote_choice, voter, authority, thread, gui):
    accepted = authority.cast_vote(voter, vote_choice)

    thread.join()

    if not accepted:
        gui.message_label.configure(text="Your vote was rejected (already voted or invalid).")
    else:
        results = authority.tally_votes()
        # Ensure both candidates are present in the results (default 0)
        results.setdefault("Candidate A", 0)
        results.setdefault("Candidate B", 0)

        a_votes = results.get("Candidate A", 0)
        b_votes = results.get("Candidate B", 0)

        if a_votes == b_votes:
            gui.message_label.configure(
                text=f"Tallying complete!\n\nIt's a tie: Candidate A and Candidate B with {a_votes} votes each"
            )
        else:
            if a_votes > b_votes:
                winner, winner_votes = "Candidate A", a_votes
                loser, loser_votes = "Candidate B", b_votes
            else:
                winner, winner_votes = "Candidate B", b_votes
                loser, loser_votes = "Candidate A", a_votes

            gui.message_label.configure(
                text=f"Tallying complete!\n\nWinner: {winner} with {winner_votes} votes\nLoser: {loser} with {loser_votes} votes"
            )

        print("\n--- Full Tally Results ---")
        print("Demo tally:", authority.tally_votes())
        print("Stored encrypted votes:", len(authority.votes))

        # Show a decrypted example (for demonstration only)
        if authority.votes:
            encrypted, pub_key, sig = authority.votes[0]
            print("Decrypted first voter:", authority.decrypt_vote(encrypted))
            # Show debug info for the last vote (the one just cast)
            last_index = len(authority.votes) - 1
            debug = authority.get_vote_debug_info(last_index)
            if debug:
                print()
                print("--- Vote debug info (last vote) ---")
                print("Decrypted JSON:", debug["decrypted_vote"])
                print()
                print("Encrypted (base64):", debug["encrypted_base64"])
                print()
                print("Signature (hex):", debug["signature_hex"])
                print()
                print("SHA256(vote):", debug["vote_hash_hex"])
                print()
                print("Voter public PEM:\n", debug["voter_pub_pem"])


def submit_random_votes(authority):
    voters = [
        Voter("Alice"),
        Voter("Bob"),
        Voter("Carol"),
        Voter("Daisy"),
        Voter("Ezra"),
        Voter("Finley"),
        Voter("Gavin"),
        Voter("Hannah"),
        Voter("Ivan"),
        Voter("Julia"),
    ]

    for v in voters:
        # Register each random voter so their votes are accepted
        try:
            authority.register_voter(v)
        except Exception:
            pass
        authority.cast_vote(v, random.choice(["Candidate A", "Candidate B"]))


def main():
    authority = ElectionAuthority()

    thread = threading.Thread(
        target=submit_random_votes, args=(authority,), daemon=True
    )
    thread.start()

    def create_voter_callback(name):
        v = Voter(name)
        # register the voter with the authority
        authority.register_voter(v)
        return v

    def simulate_other_vote(choice):
        """Create a new temporary voter and cast a vote for `choice`.

        Returns True if the simulated vote was accepted, False otherwise.
        """
        sim_name = f"Sim-{random.randint(1000,9999)}"
        sim_voter = Voter(sim_name)
        accepted = authority.cast_vote(sim_voter, choice)
        print(f"Simulated voter '{sim_name}' -> {choice} accepted={accepted}")

        # If the vote was rejected because the voter was unregistered, print details
        if not accepted:
            if authority.unrecognized_voters:
                # Print the most recent unrecognized attempt (should be this one)
                info = authority.unrecognized_voters[-1]
                print("--- Fake voter detected ---")
                print(f"Name: {info.get('name')}")
                print(f"Choice: {info.get('vote_choice')}")
                try:
                    print(f"Voter public key (PEM or bytes): {info.get('pub_key')[:64]}...")
                except Exception:
                    print("Voter public key: <unavailable>")
            else:
                print("Vote rejected (unknown reason).")
        else:
            # Optionally show debug info for the last vote
            if authority.votes:
                last_index = len(authority.votes) - 1
                debug = authority.get_vote_debug_info(last_index)
                if debug:
                    print("--- Simulated vote debug info ---")
                    print("Decrypted JSON:", debug["decrypted_vote"])
                    print("Encrypted (base64):", debug["encrypted_base64"])
                    print("Signature (hex):", debug["signature_hex"])
                    print("SHA256(vote):", debug["vote_hash_hex"])
        return accepted

    def simulate_double_vote(choice, voter):
        # First attempt
        accepted_first = authority.cast_vote(voter, choice)
        print(f"Double-vote test: first attempt for '{voter.name}' -> {choice} accepted={accepted_first}")

        # Second attempt (should be rejected)
        accepted_second = authority.cast_vote(voter, choice)
        print(f"Double-vote test: second attempt for '{voter.name}' -> {choice} accepted={accepted_second}")

        if not accepted_second:
            print("Second vote rejected — double-voting prevented.")
        else:
            print("Second vote accepted (unexpected).")

        return (accepted_first, accepted_second)

    gui = UserGui(
        on_submit=lambda vote, voter: submit_user_vote(vote, voter, authority, thread, gui),
        on_create=create_voter_callback,
        on_simulate=simulate_other_vote,
        on_double=simulate_double_vote,
    )
    gui.root.mainloop()


if __name__ == "__main__":
    main()
