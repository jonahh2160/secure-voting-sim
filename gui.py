import customtkinter as ctk
import random


class UserGui:
    def __init__(self, on_submit, on_create=None, on_simulate=None, on_double=None):
        ctk.set_appearance_mode("System")

        self.root = ctk.CTk()
        self.root.title("Secure Voting Sim")
        self.root.geometry("700x300")

        self.submit_callback = on_submit
        # callback that takes a name and returns a Voter instance (or None)
        self.create_callback = on_create
        # optional callback to simulate other votes (not used by default UI)
        self.simulate_callback = on_simulate
        # optional callback to attempt double voting for the current voter
        self.double_callback = on_double
        self.user_voter = None

        self.create_widgets()

    def create_widgets(self):
        label = ctk.CTkLabel(self.root, text="Please select a candidate.")
        label.pack(pady=20)

        # Voter creation widgets
        name_label = ctk.CTkLabel(self.root, text="Enter voter name:")
        name_label.pack()
        self.name_entry = ctk.CTkEntry(self.root)
        self.name_entry.pack(pady=6)
        self.create_button = ctk.CTkButton(
            self.root, text="Create Voter", command=self.handle_create
        )
        self.create_button.pack(pady=6)

        # Button to add a fake voter into the simulation (will be handled by main)
        self.fake_button = ctk.CTkButton(
            self.root, text="Add Fake Voter", command=self.handle_fake
        )
        self.fake_button.pack(pady=6)

        # Button to attempt to submit two votes with the same voter
        self.double_button = ctk.CTkButton(
            self.root, text="Attempt Double Vote", command=self.handle_double
        )

        # Candidate selection - initially hidden until voter is created
        self.radio_var = ctk.StringVar(value="No Vote")

        self.radio_A = ctk.CTkRadioButton(
            self.root, text="Candidate A", value="Candidate A", variable=self.radio_var
        )

        self.radio_B = ctk.CTkRadioButton(
            self.root, text="Candidate B", value="Candidate B", variable=self.radio_var
        )

        self.submit_button = ctk.CTkButton(
            self.root, text="Submit", command=self.handle_vote
        )
        # Do not pack candidate controls until a voter is created

        # Button shown after a vote is tallied to allow creating another voter
        self.new_voter_button = ctk.CTkButton(
            self.root, text="Create Another Voter", command=self.reset_after_vote
        )

        self.message_label = ctk.CTkLabel(self.root, text="")
        self.message_label.pack(pady=10)

    def handle_vote(self):
        if not self.user_voter:
            self.message_label.configure(text="Please create a voter first.")
            return

        self.radio_A.configure(state="disabled")
        self.radio_B.configure(state="disabled")
        self.submit_button.configure(state="disabled")
        self.message_label.configure(text="Tallying votes...")
        self.root.update_idletasks()

        vote = self.radio_var.get()
        # pass the created voter to the submit callback
        # The callback may perform tallying and update the message label.
        self.submit_callback(vote, self.user_voter)

        # After submission and tallying complete, hide candidate controls
        try:
            self.radio_A.pack_forget()
            self.radio_B.pack_forget()
            self.submit_button.pack_forget()
        except Exception:
            pass

        # Show a button which the user can click to create another voter
        # This avoids immediately clearing the screen so the user can read results.
        try:
            self.new_voter_button.pack(pady=10)
        except Exception:
            pass

        # Show the double-vote button now that a vote has been submitted
        # Also re-show candidate radio buttons (reset selection) so the voter
        # must actively select a candidate for the double-vote attempt.
        try:
            # Reset selection to force the user to pick again
            try:
                self.radio_var.set("No Vote")
            except Exception:
                pass

            # Re-pack the candidate radio buttons and enable them
            try:
                self.radio_A.pack(pady=6)
                self.radio_B.pack(pady=6)
                self.radio_A.configure(state="normal")
                self.radio_B.configure(state="normal")
            except Exception:
                pass

            self.double_button.pack(pady=6)
            self.double_button.configure(state="normal")
        except Exception:
            pass

    def handle_fake(self):
        """Trigger the simulate callback to add a fake (unregistered) voter.

        Uses the currently selected candidate if any, otherwise picks one at random.
        """
        if not self.simulate_callback:
            self.message_label.configure(text="No simulate callback available.")
            return

        choice = self.radio_var.get()
        if choice == "No Vote":
            choice = random.choice(["Candidate A", "Candidate B"])

        accepted = self.simulate_callback(choice)
        if not accepted:
            # Let user know a fake voter was added and caught; details shown in CLI
            self.message_label.configure(text="Fake voter detected — see CLI for details.")
        else:
            self.message_label.configure(text="Fake voter accepted (unexpected).")

    def handle_double(self):
        """Attempt to submit two votes for the currently-created voter.

        Expects `self.double_callback` to accept `(choice, voter)` and return
        a tuple like `(accepted_first, accepted_second)` so the GUI can show results.
        """
        if not self.double_callback:
            self.message_label.configure(text="No double-vote callback available.")
            return

        if not self.user_voter:
            self.message_label.configure(text="Create a voter first to attempt double voting.")
            return

        choice = self.radio_var.get()
        if choice == "No Vote":
            self.message_label.configure(text="Please select a candidate first.")
            return

        try:
            accepted_first, accepted_second = self.double_callback(choice, self.user_voter)
        except Exception:
            # If the callback doesn't return a tuple, handle gracefully
            self.message_label.configure(text="Double-vote attempt completed. Check CLI for details.")
            return

        if accepted_first and not accepted_second:
            self.message_label.configure(text="First accepted; second rejected (double-vote prevented).")
        elif accepted_first and accepted_second:
            self.message_label.configure(text="Both votes accepted (unexpected).")
        elif not accepted_first and not accepted_second:
            self.message_label.configure(text="Both attempts rejected.")
        else:
            self.message_label.configure(text="First rejected; second accepted (unexpected).")

    def handle_create(self):
        name = self.name_entry.get().strip()
        # Reject empty or whitespace-only names
        if not name:
            self.message_label.configure(text="Please enter a non-empty name to create a voter.")
            return

        if not self.create_callback:
            self.message_label.configure(text="No create callback provided.")
            return

        voter = self.create_callback(name)
        if voter:
            self.user_voter = voter
            self.create_button.configure(state="disabled")
            self.name_entry.configure(state="disabled")
            # Show and enable candidate controls now that a voter exists
            self.radio_A.pack(pady=10)
            self.radio_B.pack(pady=10)
            # Ensure radio buttons are enabled (they may have been disabled after previous vote)
            try:
                self.radio_A.configure(state="normal")
                self.radio_B.configure(state="normal")
            except Exception:
                pass
            self.submit_button.pack(pady=10)
            self.submit_button.configure(state="normal")
            # Hide the fake-voter button once a real voter is created
            try:
                self.fake_button.pack_forget()
            except Exception:
                pass
            self.message_label.configure(text=f"Voter '{name}' created. You may now submit.")
        else:
            self.message_label.configure(text="Failed to create voter.")

    def reset_after_vote(self):
        # Hide post-vote button and any candidate controls
        try:
            self.new_voter_button.pack_forget()
            self.radio_A.pack_forget()
            self.radio_B.pack_forget()
            self.submit_button.pack_forget()
            try:
                self.double_button.pack_forget()
            except Exception:
                pass
        except Exception:
            pass

        # Reset to initial creation state
        self.user_voter = None
        self.create_button.configure(state="normal")
        self.name_entry.configure(state="normal")
        try:
            self.name_entry.delete(0, "end")
        except Exception:
            pass

        # Re-show the fake-voter button when returning to creation state
        try:
            self.fake_button.pack(pady=6)
            self.fake_button.configure(state="normal")
        except Exception:
            pass

        # Clear any previous tally/result message so the screen looks fresh
        try:
            self.message_label.configure(text="")
        except Exception:
            pass

        # Reset candidate selection so no option is pre-selected
        try:
            self.radio_var.set("No Vote")
        except Exception:
            pass

        # Ensure radio buttons are enabled for the next voter
        try:
            self.radio_A.configure(state="normal")
            self.radio_B.configure(state="normal")
        except Exception:
            pass

        # Move focus to the name entry for quick next input
        try:
            self.name_entry.focus()
        except Exception:
            pass
