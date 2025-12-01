import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from vote_manager import VoteManager
import uuid

class VotingApp:
    def __init__(self):
        # Initialize the vote manager
        self.vote_manager = VoteManager()
        
        # Set up the main window
        self.window = ctk.CTk()
        self.window.title("Secure Voting System")
        self.window.geometry("400x500")
        
        # Create the main frame
        self.main_frame = ctk.CTkFrame(self.window)
        self.main_frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Welcome label
        self.welcome_label = ctk.CTkLabel(
            self.main_frame,
            text="Welcome to Secure Voting",
            font=("Helvetica", 24)
        )
        self.welcome_label.pack(pady=20)
        
        # Voter ID entry
        self.voter_id = ctk.CTkEntry(
            self.main_frame,
            placeholder_text="Enter your Voter ID"
        )
        self.voter_id.pack(pady=10)
        
        # Generate Voter ID button
        self.generate_id_btn = ctk.CTkButton(
            self.main_frame,
            text="Generate Voter ID",
            command=self.generate_voter_id
        )
        self.generate_id_btn.pack(pady=10)
        
        # Candidates frame
        self.candidates_frame = ctk.CTkFrame(self.main_frame)
        self.candidates_frame.pack(pady=20, fill="both", expand=True)
        
        # Candidate selection label
        self.select_label = ctk.CTkLabel(
            self.candidates_frame,
            text="Select your candidate:",
            font=("Helvetica", 16)
        )
        self.select_label.pack(pady=10)
        
        # Candidate radio buttons
        self.selected_candidate = tk.StringVar(value="")
        for candidate in self.vote_manager.candidates:
            btn = ctk.CTkRadioButton(
                self.candidates_frame,
                text=candidate,
                variable=self.selected_candidate,
                value=candidate
            )
            btn.pack(pady=5)
        
        # Vote button
        self.vote_btn = ctk.CTkButton(
            self.main_frame,
            text="Cast Vote",
            command=self.cast_vote
        )
        self.vote_btn.pack(pady=20)
        
        # Results button
        self.results_btn = ctk.CTkButton(
            self.main_frame,
            text="View Results",
            command=self.show_results
        )
        self.results_btn.pack(pady=10)
    
    def generate_voter_id(self):
        """Generate a unique voter ID."""
        voter_id = str(uuid.uuid4())[:8]
        self.voter_id.delete(0, "end")
        self.voter_id.insert(0, voter_id)
    
    def cast_vote(self):
        """Cast a vote for the selected candidate."""
        voter_id = self.voter_id.get().strip()
        selected_candidate = self.selected_candidate.get()
        
        if not voter_id:
            messagebox.showerror("Error", "Please enter or generate a Voter ID")
            return
        
        if not selected_candidate:
            messagebox.showerror("Error", "Please select a candidate")
            return
        
        # Attempt to cast the vote
        if self.vote_manager.cast_vote(voter_id, selected_candidate):
            messagebox.showinfo("Success", "Your vote has been cast successfully!")
            # Save votes after each successful vote
            self.vote_manager.save_votes()
            # Clear the form
            self.voter_id.delete(0, "end")
            self.selected_candidate.set("")
        else:
            messagebox.showerror("Error", "This Voter ID has already been used")
    
    def show_results(self):
        """Display the current voting results in both console and GUI."""
        results = self.vote_manager.count_votes()
        total_votes = self.vote_manager.get_total_votes()
        
        # Print results to console
        print("\n" + "="*40)
        print("VOTING RESULTS")
        print("="*40)
        print(f"Total Votes Cast: {total_votes}\n")
        
        for candidate, votes in results.items():
            percentage = (votes / total_votes * 100) if total_votes > 0 else 0
            print(f"{candidate}: {votes} votes ({percentage:.1f}%)")
        
        print("="*40 + "\n")
        
        # Also display in GUI popup
        results_text = f"Total Votes: {total_votes}\n\n"
        for candidate, votes in results.items():
            percentage = (votes / total_votes * 100) if total_votes > 0 else 0
            results_text += f"{candidate}: {votes} votes ({percentage:.1f}%)\n"
        
        messagebox.showinfo("Voting Results", results_text)
    
    def run(self):
        """Start the voting application."""
        # Start with fresh votes each session (comment out if you want to keep votes)
        self.vote_manager.votes = []
        self.vote_manager.voters = set()
        
        # Uncomment below to load previous votes instead:
        # self.vote_manager.load_votes()
        
        # Run the main window
        self.window.mainloop()


def main():
    app = VotingApp()
    app.run()


if __name__ == "__main__":
    main()
