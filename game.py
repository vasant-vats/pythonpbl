import tkinter as tk
from tkinter import scrolledtext, messagebox
from PIL import Image, ImageTk

# ==============================================================================
# == GAME ENGINE (BACK-END)
# ==============================================================================

class GameEngine:
    """
    This is the "Back-end".
    It holds all game logic, state, rooms, and puzzle info.
    It does NOT interact with Tkinter at all.
    """
    def __init__(self):
        self.rooms = self.create_rooms()
        self.current_room = "Entrance"
        self.inventory = []
        self.health = 100
        self.game_over = False
        self.clues_found = [] # To store clues for the puzzle
        self.puzzle_solved = False
        self.treasure_revealed = False # State for when treasure is visible

    def create_rooms(self):
        """
        Creates the dictionary of rooms, connections, items, clues, and images.
        """
        rooms = {
            "Entrance": {
                "east": "Library", "north": "Garden",
                "description": "You are at the grand entrance of the haunted mansion. Cobwebs hang from the ceiling, and a cold breeze chills you to the bone.",
                "item": None, "clue": None, "image": "entrance.png"
            },
            "Garden": {
                "south": "Entrance", "east": "Hallway",
                "description": "Moonlight filters through the overgrown vines... On a sundial, an inscription reads: 'The first letter of the *blue* moon.'",
                "item": "Old Map", "clue": "CLUE_B", "image": "garden.png" 
            },
            "Library": {
                "west": "Entrance", "east": "Treasure Room", "north": "Study Room",
                "description": "Dusty library with towering bookshelves. A faded book has a note: 'The last sound of *true*.'",
                "item": "Golden Key", "clue": "CLUE_U", "image": "library.png"
            },
            "Study Room": {
                "south": "Library",
                "description": "Quiet study room with a flickering candle. On the desk is a carving of a SKULL. A note beside it reads: 'The final letter is the clue.'",
                "item": "Health Potion", "clue": "CLUE_L", "image": "study_room.png"
            },
            "Hallway": {
                "west": "Garden", "east": "Dining Room",
                "description": "Long, narrow hallway with creaky wooden floors. Old portraits seem to follow your every move.",
                "item": None, "clue": None, "image": "hallway.png"
            },
            "Dining Room": {
                "west": "Hallway", "north": "Basement",
                "description": "Dusty dining room with broken chairs. On a portrait, scratched: 'The *end* of the puzzl*e*.'",
                "item": "Silver Key", "clue": "CLUE_E", "image": "dining_room.png"
            },
            "Basement": {
                "south": "Dining Room",
                "description": "Pitch-dark basement. Chains rattle and you hear eerie whispers. This place feels dangerous...",
                "item": None, "clue": None, "image": "basement.png"
            },
            "Treasure Room": {
                "west": "Library",
                "description": "A magnificent Treasure Chest sits at the center, locked with an ancient mechanism. You need to enter a secret word to open it!",
                "item": None, 
                "clue": None, 
                "image": "treasure_room_closed.png",  # Use closed chest
                "image_open": "treasure_room_open.png" # Add open chest
            }
        }
        return rooms

    def get_initial_status(self):
        """Returns the starting description of the game."""
        return self.rooms[self.current_room]["description"]

    def get_room_image_path(self):
        """
        Returns the path to the current room's image.
        Checks for special states, like the solved treasure room.
        """
        # Check for the solved puzzle state first
        if self.current_room == "Treasure Room" and self.puzzle_solved:
            return f"images/{self.rooms[self.current_room]['image_open']}"
        
        # Otherwise, return the default room image
        return f"images/{self.rooms[self.current_room]['image']}"

    def process_movement(self, direction):
        """
        Handles 'go' commands.
        Updates current_room, triggers encounters, and returns a message.
        """
        if self.game_over:
            return "The game is over."

        if direction in self.rooms[self.current_room]:
            self.current_room = self.rooms[self.current_room][direction]
            
            # Get description based on puzzle state for Treasure Room
            if self.current_room == "Treasure Room" and self.puzzle_solved:
                message = "The room is bathed in golden light. The magnificent Treasure Chest sits open before you!"
            else:
                 message = self.rooms[self.current_room]["description"]

            if self.current_room == "Treasure Room" and not self.treasure_revealed:
                self.treasure_revealed = True
                message += "\nYou have found the Treasure Room! The chest awaits."
                if len(self.clues_found) < 4:
                    message += "\nYou feel you're missing some information to open it."
                else:
                    message += "\nYou have gathered all the clues! Try to solve the puzzle."

            encounter_message = self.encounter_enemy()
            if encounter_message:
                message += "\n" + encounter_message

            if self.health <= 0:
                self.game_over = True
                message += "\nYou have perished in the haunted mansion. Game Over."
            
            return message
        else:
            return "You can't go that way!"

    def process_get_item(self):
        """
        Handles 'get' commands.
        Updates inventory, health (for potion), and returns a message.
        Also collects clues.
        """
        if self.game_over:
            return "The game is over."

        item = self.rooms[self.current_room]["item"]
        clue = self.rooms[self.current_room]["clue"]
        message = ""

        if item:
            message += f"You picked up: {item}"
            self.inventory.append(item)
            self.rooms[self.current_room]["item"] = None  # Remove item from room

            if item == "Health Potion":
                self.health += 20
                message += "\nYou feel refreshed! +20 health."
            elif item == "Old Map":
                message += "\nThe map shows a clearer path."
        else:
            message += "There is nothing to pick up here."
        
        if clue and clue not in self.clues_found:
            self.clues_found.append(clue)
            if item: message += "\n"
            message += f"You discovered a new clue! You now have {len(self.clues_found)} clues."
        
        return message

    def encounter_enemy(self):
        """Handles encounters and returns an encounter message."""
        if self.current_room == "Basement":
            if "Silver Key" in self.inventory:
                self.health -= 10
                return "A Skeleton emerges! You fight it off with your Silver Key! (-10 health)"
            else:
                self.health -= 40
                return "A Skeleton emerges! You have no weapon and it attacks! (-40 health)"
        elif self.current_room == "Hallway":
            self.health -= 5
            return "A ghostly chill passes through you... (-5 health)"
        elif self.current_room == "Garden" and "Old Map" not in self.inventory:
            self.health -= 2
            return "Thorns scratch you as you move. (-2 health)"
        return ""

    def get_player_stats(self):
        """Returns the current health and inventory for the GUI to display."""
        inv_str = ", ".join(self.inventory) if self.inventory else "Empty"
        return {
            "health": self.health,
            "inventory": inv_str
        }
    
    def attempt_puzzle(self, solution_attempt):
        """Checks the puzzle solution."""
        if self.current_room != "Treasure Room":
            return "You must be in the Treasure Room to solve the puzzle."
        if self.puzzle_solved:
            return "The treasure chest is already open!"

        # Check if all clues are found
        if len(self.clues_found) < 4:
            return f"You need {4 - len(self.clues_found)} more clues to solve this puzzle!"
        
        correct_solution = "BLUE"
        if solution_attempt.strip().upper() == correct_solution:
            self.puzzle_solved = True
            self.game_over = True
            # New message for when the chest opens
            return "\n\n*** With a click, the Treasure Chest springs open! You have found the treasure! YOU WIN! ***"
        else:
            self.health -= 10
            if self.health <= 0:
                self.game_over = True
                return f"Incorrect! A trap zaps you... You have perished. Game Over."
            return f"Incorrect! A trap zaps you for 10 health. (Health: {self.health})"

# ==============================================================================
# == GAME APP (FRONT-END)
# ==============================================================================

class GameApp:
    """
    This is the "Front-end" (Layout and Bug Fixes).
    Uses tk.Canvas for a full-screen, layered GUI with animation.
    """
    def __init__(self, root):
        self.engine = GameEngine()
        self.root = root
        self.root.title("Haunted Mansion Treasure Hunt")
        self.root.geometry("800x600")
        self.root.resizable(False, False)

        # Image references
        self.current_room_image = None
        self.player_img = None
        self.player_sprite = None

        # Create the main canvas
        self.canvas = tk.Canvas(self.root, width=800, height=600, bg="black")
        self.canvas.pack()

        # Widget references
        self.main_text_widget = None
        self.health_text, self.inventory_text, self.clues_text = None, None, None
        self.btn_north, self.btn_south, self.btn_east, self.btn_west, self.btn_get = None, None, None, None, None
        self.puzzle_frame, self.puzzle_entry, self.btn_solve_puzzle = None, None, None

        self.show_instructions_screen()

    def show_instructions_screen(self):
        """Displays game instructions ON TOP of the canvas. (Fixed Layout)"""
        try:
            img_path = "images/entrance.png" 
            img = Image.open(img_path)
            img = img.resize((800, 600), Image.LANCZOS)
            self.current_room_image = ImageTk.PhotoImage(img)
            self.canvas.create_image(0, 0, image=self.current_room_image, anchor="nw", tags="background")
        except Exception as e:
            print(f"Error loading title image: {e}")

        # Made the box smaller (100, 100, 700, 500)
        self.canvas.create_rectangle(100, 100, 700, 500, fill="black", outline="", stipple="gray50", tags="instructions")
        
        title_font = ("Arial", 28, "bold")
        text_font = ("Arial", 14)
        self.canvas.create_text(400, 150, text="HAUNTED MANSION TREASURE HUNT", font=title_font, fill="white", tags="instructions")
        instructions = """
        Explore the mansion, find clues, and discover the hidden treasure!
        - Use the navigation buttons to move between rooms.
        - Use "Get Item/Clue" to interact with your surroundings.
        - Find all the clues to solve the final puzzle in the Treasure Room.
        - Beware of dangers! Keep an eye on your Health.
        Good luck, adventurer!
        """
        self.canvas.create_text(400, 280, text=instructions, font=text_font, fill="white", justify="center", width=550, tags="instructions")
        self.start_button = tk.Button(self.root, text="Start Game", font=("Arial", 16, "bold"), bg="#aaffaa", command=self.start_game)
        
        self.canvas.create_window(400, 450, window=self.start_button, tags="instructions")

    def start_game(self):
        """Removes instructions and draws the main game UI."""
        self.canvas.delete("instructions")
        self.start_button.destroy()
        self.create_game_ui()
        initial_status = self.engine.get_initial_status()
        self.update_main_text(initial_status)
        self.update_status_display()
        self.update_room_image()

    def create_game_ui(self):
        """Creates the main game interface elements. (Fixed Layout)"""
        
        # 1. Text box (Shorter and lower)
        self.main_text_widget = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, state='disabled', font=("Arial", 11), height=8, bg="black", fg="white", insertbackground="white", relief="flat")
        self.canvas.create_window(400, 550, window=self.main_text_widget, width=760, height=100)

        # 2. Buttons (Fixed spacing)
        self.btn_north = tk.Button(self.root, text="Go North", command=lambda: self.handle_move("north"))
        self.btn_west = tk.Button(self.root, text="Go West", command=lambda: self.handle_move("west"))
        self.btn_east = tk.Button(self.root, text="Go East", command=lambda: self.handle_move("east"))
        self.btn_south = tk.Button(self.root, text="Go South", command=lambda: self.handle_move("south"))
        self.btn_get = tk.Button(self.root, text="Get Item/Clue", command=self.handle_get_item, bg="#c2f0c2", font=("Arial", 10, "bold"))
        
        self.canvas.create_window(700, 310, window=self.btn_get, width=120, height=30)
        
        btn_width = 80 
        self.canvas.create_window(700, 360, window=self.btn_north, width=btn_width)
        self.canvas.create_window(610, 400, window=self.btn_west, width=btn_width)
        self.canvas.create_window(700, 400, window=self.btn_south, width=btn_width)
        self.canvas.create_window(790, 400, window=self.btn_east, width=btn_width)

        # 3. Status text
        status_font = ("Arial", 12, "bold")
        self.canvas.create_text(21, 21, anchor="nw", font=status_font, fill="black", text="Health: 100", tags="health_shadow")
        self.health_text = self.canvas.create_text(20, 20, anchor="nw", font=status_font, fill="white", text="Health: 100", tags="health_text")
        
        self.canvas.create_text(21, 46, anchor="nw", font=status_font, fill="black", text="Inventory: Empty", tags="inv_shadow")
        self.inventory_text = self.canvas.create_text(20, 45, anchor="nw", font=status_font, fill="white", text="Inventory: Empty", tags="inv_text")
        
        self.canvas.create_text(21, 71, anchor="nw", font=status_font, fill="black", text="Clues: 0", tags="clues_shadow")
        self.clues_text = self.canvas.create_text(20, 70, anchor="nw", font=status_font, fill="white", text="Clues: 0", tags="clues_text")
        
        # 4. Puzzle frame
        self.puzzle_frame = tk.Frame(self.root)
        self.puzzle_entry = tk.Entry(self.puzzle_frame, width=12)
        self.puzzle_entry.pack(side=tk.LEFT, padx=5)
        self.btn_solve_puzzle = tk.Button(self.puzzle_frame, text="Solve", command=self.handle_solve_puzzle, bg="#ffddaa")
        self.btn_solve_puzzle.pack(side=tk.LEFT)

        # 5. Add the player sprite
        try:
            img = Image.open("images/player.png")
            img = img.resize((img.width * 2, img.height * 2), Image.LANCZOS) 
            self.player_img = ImageTk.PhotoImage(img)
            self.player_sprite = self.canvas.create_image(400, 350, image=self.player_img, tags="player")
        except Exception as e:
            print(f"Error loading player.png: {e}")

    def handle_move(self, direction):
        """This now *only* starts the animation."""
        if direction in self.engine.rooms[self.engine.current_room]:
            self.animate_move(direction)
        else:
            self.update_main_text("You can't go that way!")

    def animate_move(self, direction):
        """Disables buttons and starts the animation loop."""
        self.disable_game_buttons()

        if direction == "north":
            target_x, target_y = 400, -50
        elif direction == "south":
            target_x, target_y = 400, 650
        elif direction == "west":
            target_x, target_y = -50, 350
        elif direction == "east":
            target_x, target_y = 850, 350
        else:
            self.enable_game_buttons()
            return

        self._move_step(target_x, target_y, direction)

    def _move_step(self, target_x, target_y, direction):
        """The recursive animation loop. (Fixed Loop Bug)"""
        x, y = self.canvas.coords(self.player_sprite)

        # Check if we have arrived at the target (using a 10px buffer)
        if abs(x - target_x) < 10 and abs(y - target_y) < 10:
            
            if direction == "center":
                # --- Arrived at Center ---
                self.canvas.coords(self.player_sprite, 400, 350)
                self.enable_game_buttons()
                return 
            
            else:
                # --- Arrived at Edge (e.g., "north") ---
                message = self.engine.process_movement(direction)
                self.update_game_state(message) 
                
                if direction == "north": new_x, new_y = 400, 550
                elif direction == "south": new_x, new_y = 400, 50
                elif direction == "west": new_x, new_y = 750, 350
                else: new_x, new_y = 50, 350 # east
                
                self.canvas.coords(self.player_sprite, new_x, new_y)
                self._move_step(400, 350, "center")
                return 

        # --- Animation is in progress, keep moving ---
        step_size = 5 
        if direction == "center":
            step_size = 4
            target_x, target_y = 400, 350 # Ensure target is center

        if x < target_x: x += step_size
        if x > target_x: x -= step_size
        if y < target_y: y += step_size
        if y > target_y: y -= step_size
        
        self.canvas.coords(self.player_sprite, x, y)
        self.root.after(20, lambda: self._move_step(target_x, target_y, direction))

    def handle_get_item(self):
        message = self.engine.process_get_item()
        self.update_game_state(message)

    def handle_solve_puzzle(self):
        solution = self.puzzle_entry.get()
        message = self.engine.attempt_puzzle(solution)
        self.update_game_state(message) 
        
        if self.engine.puzzle_solved:
            messagebox.showinfo("Victory!", "You have solved the puzzle and won!")
        elif self.engine.game_over:
            messagebox.showinfo("Game Over", "You failed and perished!")

    def update_game_state(self, message):
        """Single function to update all UI elements *except* player animation."""
        self.update_main_text(message)
        self.update_status_display()
        self.update_room_image()
        self.check_puzzle_visibility()
        if self.engine.game_over:
            self.disable_game_buttons()

    def update_main_text(self, message):
        if not self.main_text_widget: return
        self.main_text_widget.config(state='normal')
        self.main_text_widget.insert(tk.END, message + "\n\n")
        self.main_text_widget.config(state='disabled')
        self.main_text_widget.see(tk.END)

    def update_status_display(self):
        """Fetches new stats and updates the text on the canvas."""
        stats = self.engine.get_player_stats()
        clue_text = f"Clues: {len(self.engine.clues_found)}"
        health_text = f"Health: {stats['health']}"
        inv_text = f"Inventory: {stats['inventory']}"

        # Update text and shadows
        self.canvas.itemconfig(self.health_text, text=health_text)
        self.canvas.itemconfig(self.canvas.find_withtag("health_shadow"), text=health_text)
        self.canvas.itemconfig(self.inventory_text, text=inv_text)
        self.canvas.itemconfig(self.canvas.find_withtag("inv_shadow"), text=inv_text)
        self.canvas.itemconfig(self.clues_text, text=clue_text)
        self.canvas.itemconfig(self.canvas.find_withtag("clues_shadow"), text=clue_text)

    def update_room_image(self):
        """Loads and displays the image for the current room."""
        try:
            # This now gets the correct image path (open/closed)
            image_path = self.engine.get_room_image_path() 
            img = Image.open(image_path)
            img = img.resize((800, 600), Image.LANCZOS)
            self.current_room_image = ImageTk.PhotoImage(img)
            
            bg = self.canvas.find_withtag("background")
            if bg:
                self.canvas.itemconfig(bg, image=self.current_room_image)
            else:
                self.canvas.create_image(0, 0, image=self.current_room_image, anchor="nw", tags="background")
            self.canvas.lower("background")
        except Exception as e:
            print(f"Error updating image: {e}")

    def check_puzzle_visibility(self):
        """Shows or hides the puzzle input frame."""
        if self.engine.current_room == "Treasure Room" and self.engine.treasure_revealed and not self.engine.puzzle_solved:
            self.canvas.create_window(700, 260, window=self.puzzle_frame, tags="puzzle")
        else:
            self.canvas.delete("puzzle")

    def disable_game_buttons(self):
        """Disables all interactive game buttons."""
        self.btn_north.config(state='disabled')
        self.btn_south.config(state='disabled')
        self.btn_east.config(state='disabled')
        self.btn_west.config(state='disabled')
        self.btn_get.config(state='disabled')
        if self.btn_solve_puzzle:
            self.btn_solve_puzzle.config(state='disabled')
            self.puzzle_entry.config(state='disabled')
    
    def enable_game_buttons(self):
        """Enables game buttons, if the game isn't over."""
        if self.engine.game_over:
            return
            
        self.btn_north.config(state='normal')
        self.btn_south.config(state='normal')
        self.btn_east.config(state='normal')
        self.btn_west.config(state='normal')
        self.btn_get.config(state='normal')
        if self.btn_solve_puzzle:
            self.btn_solve_puzzle.config(state='normal')
            self.puzzle_entry.config(state='normal')

# ==============================================================================
# == GAME RUNNER
# ==============================================================================

if __name__ == "__main__":
    root = tk.Tk()
    app = GameApp(root)
    root.mainloop()