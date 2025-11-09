def initialize_game():
    """
    Initializes the game state.
    Returns the starting room, empty inventory, full health, and game_over flag.
    """
    current_room = "Entrance"
    inventory = []
    health = 100
    game_over = False
    return current_room, inventory, health, game_over


def show_instructions():
    """
    Prints the instructions for the game.
    """
    print("\nWELCOME TO THE TREASURE HUNT ADVENTURE!")
    print("Explore the haunted mansion and find the hidden treasure!\n")
    print("Commands you can use:")
    print("  go [direction]  - move between rooms (north, south, east, west)")
    print("  get             - pick up an item in the room")
    print("  inventory       - view your collected items")
    print("  health          - check your current health status")
    print("  look            - recheck the room description")
    print("  quit            - exit the game")
    print("Explore carefully, the mansion is full of surprises!\n")


def create_rooms():
    """
    Creates the dictionary of rooms, their connections, items, and descriptions.
    """
    rooms = {
        "Entrance": {
            "east": "Library",
            "north": "Garden",
            "description": "You are at the grand entrance of the haunted mansion. "
                           "Cobwebs hang from the ceiling, and a cold breeze chills you to the bone.",
            "item": None
        },
        "Garden": {
            "south": "Entrance",
            "east": "Hallway",
            "description": "Moonlight filters through the overgrown vines. "
                           "You notice an Old Map partially hidden under the leaves.",
            "item": "Old Map"
        },
        "Library": {
            "west": "Entrance",
            "east": "Treasure Room",
            "north": "Study Room",
            "description": "Dusty library filled with towering bookshelves. "
                           "A Golden Key rests on an old wooden table, glimmering faintly.",
            "item": "Golden Key"
        },
        "Study Room": {
            "south": "Library",
            "description": "Quiet study room with a flickering candle. "
                           "A glowing Health Potion lies on the desk, inviting you to pick it up.",
            "item": "Health Potion"
        },
        "Hallway": {
            "west": "Garden",
            "east": "Dining Room",
            "description": "Long, narrow hallway with creaky wooden floors. "
                           "Old portraits seem to follow your every move.",
            "item": None
        },
        "Dining Room": {
            "west": "Hallway",
            "north": "Basement",
            "description": "Dusty dining room with broken chairs. "
                           "A Silver Key glints on shattered glass on the floor.",
            "item": "Silver Key"
        },
        "Basement": {
            "south": "Dining Room",
            "description": "Pitch-dark basement. Chains rattle and you hear eerie whispers. "
                           "This place feels dangerous...",
            "item": None
        },
        "Treasure Room": {
            "west": "Library",
            "description": "The room is bathed in golden light. A magnificent Treasure Chest sits at the center.",
            "item": "Treasure Chest"
        }
    }
    return rooms


def show_status(current_room, inventory, health, rooms):
    """
    Displays the player's current status, including location, health, inventory, and room description.
    """
    print("\n-----------------------------")
    print(f"You are in the {current_room}.")
    print(rooms[current_room]["description"])
    if rooms[current_room]["item"]:
        print(f"You see: {rooms[current_room]['item']}")
    print(f"Health: {health}")
    print(f"Inventory: {inventory if inventory else 'Empty'}")
    print("-----------------------------")


def encounter_enemy(current_room, health, inventory):
    """
    Handles random or fixed encounters in certain rooms.
    Adjusts health based on the encounter and items in inventory.
    """
    if current_room == "Basement":
        print("\nA Skeleton emerges from the shadows!")
        if "Silver Key" in inventory:
            print("You bravely fight it off using your Silver Key!")
            health -= 10
        else:
            print("You have no weapon! The skeleton attacks you viciously!")
            health -= 40
    elif current_room == "Hallway":
        print("\nA ghostly chill passes through you... You lose 5 health!")
        health -= 5
    elif current_room == "Garden" and "Old Map" not in inventory:
        print("\nThorns scratch you as you move through the overgrown vines. You lose 2 health.")
        health -= 2
    return health


def get_item(current_room, rooms, inventory, health):
    """
    Allows the player to pick up an item in the current room.
    Updates inventory and health if applicable.
    Returns updated inventory, health, and a flag indicating if the treasure was found.
    """
    item = rooms[current_room]["item"]
    if item:
        print(f"\nYou picked up: {item}")
        inventory.append(item)
        rooms[current_room]["item"] = None
        if item == "Health Potion":
            health += 20
            print("You feel refreshed! +20 health.")
        elif item == "Old Map":
            print("The map reveals a secret clue: The treasure lies east of the Library!")
        elif item == "Treasure Chest":
            print("\nCongratulations! You found the legendary Treasure Chest and won the game!")
            return inventory, health, True
    else:
        print("\nThere is nothing to pick up here.")
    return inventory, health, False


def main():
    show_instructions()
    current_room, inventory, health, game_over = initialize_game()
    rooms = create_rooms()

    while not game_over:
        show_status(current_room, inventory, health, rooms)
        move = input("\nEnter your command: ").strip().lower()

        if move == "quit":
            print("\nThanks for playing! Goodbye!")
            game_over = True

        elif move == "inventory":
            print(f"\nYour items: {inventory if inventory else 'You have nothing yet.'}")

        elif move == "health":
            print(f"\nCurrent Health: {health}")

        elif move == "look":
            print(f"\n{rooms[current_room]['description']}")
            if rooms[current_room]["item"]:
                print(f"You see: {rooms[current_room]['item']}")

        elif move.startswith("go "):
            direction = move.split(" ")[1]
            if direction in rooms[current_room]:
                current_room = rooms[current_room][direction]
                health = encounter_enemy(current_room, health, inventory)
                if health <= 0:
                    print("\nYou have perished in the haunted mansion. Game Over.")
                    game_over = True
            else:
                print("You can't go that way!")

        elif move == "get":
            inventory, health, found_treasure = get_item(current_room, rooms, inventory, health)
            if found_treasure:
                game_over = True

        else:
            print("Invalid command. Try again.")

    print("\nGame session ended. Thank you for playing!")


if __name__ == "__main__":
    main()