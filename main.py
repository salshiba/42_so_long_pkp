# Import required library
import arcade
import sys
import random

# Set global variables
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
TILE_SCALING = 4
SPRITE_SIZE = 64
PLAYER_MOVEMENT_SPEED = 3
GAME_TITLE = "SO LONG"
MAP_PATH = "so_long_maps/error.ber"


class GameView(arcade.Window):
    def __init__(self):
        # Inheritence from original Arcade class
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, GAME_TITLE)

        # Load audio files
        self.collect_coin_sound = arcade.load_sound(":resources:sounds/coin1.wav")
        self.exit_sound = arcade.load_sound(":resources:sounds/upgrade5.wav")
        self.door_sound = arcade.load_sound(":resources:sounds/jump2.wav")
        self.defeat_sound = arcade.load_sound(":resources:sounds/gameover3.wav")
        self.bgm = arcade.load_sound(":resources:music/funkyrobot.mp3")

        # Initialise variables used for the game (with type hinting)
        self.scene: arcade.Scene = None
        self.player_texture: arcade.Texture = None
        self.player_sprite: arcade.Sprite = None
        self.physics_engine: arcade.PhysicsEngineSimple = None
        self.camera: arcade.Camera2D = None
        self.gui_camera: arcade.Camera2D = None
        self.score_text: arcade.Text = None
        self.score = 0
        self.door_open_count = 0
        self.animation_timer = 0
        self.animation_state = 0
        self.patrol_checker = 0

    def flood_fill_checker(self, map_data):
        start_row, start_col = None, None
        for row_num, row in enumerate(map_data):
            for col_num, element in enumerate(row):
                if element == "P":
                    start_row, start_col = row_num, col_num

        flooded = set()

        def fill(row, col):
            if row < 0 or row >= len(map_data) or col < 0 or col >= len(map_data[0]):
                return

            if map_data[row][col] == "1":
                return

            if (row, col) in flooded:
                return

            flooded.add((row, col))

            fill(row + 1, col)  # Down
            fill(row - 1, col)  # Up
            fill(row, col + 1)  # Right
            fill(row, col - 1)  # Left

        if start_row is None:
            print("Error: No Player found in map!")
            return False

        fill(start_row, start_col)
        for row_num, row in enumerate(map_data):
            for col_num, element in enumerate(row):
                if element == "E" or element == "C":
                    if (row_num, col_num) not in flooded:
                        print("Error: Invalid map!")
                        return False
        print("Valid map.")
        return True

    def setup_map(self):
        # Use file reader to attach map file to map variable
        with open(MAP_PATH, "r") as file:
            map = file.read().splitlines()

        if not self.flood_fill_checker(map):
            sys.exit()
            return

        # Nested loop for map parsing algorithm
        for row_num, row in enumerate(map):
            for col_num, element in enumerate(row):
                x = (col_num * SPRITE_SIZE) + SPRITE_SIZE / 2
                y = SCREEN_HEIGHT - (row_num * SPRITE_SIZE) - SPRITE_SIZE / 2

                if element == "1":
                    # wall = arcade.Sprite(
                    #     ":resources:images/tiles/brickGrey.png", scale=TILE_SCALING
                    # )
                    wall = arcade.Sprite("assets/tile637.png", scale=TILE_SCALING)
                    wall.position = (x, y)
                    self.scene.add_sprite("WALLS", wall)
                elif element == "C":
                    # coin = arcade.Sprite(
                    #     ":resources:images/items/coinGold.png", scale=TILE_SCALING
                    # )
                    self.coin_anim_1 = arcade.load_texture("assets/tile218.png")
                    self.coin_anim_2 = arcade.load_texture("assets/tile218.1.png")
                    coin = arcade.Sprite(self.coin_anim_1, scale=TILE_SCALING)
                    coin.position = (x, y)
                    self.scene.add_sprite("COINS", coin)
                elif element == "P":
                    # self.player_texture = arcade.load_texture(
                    #     ":resources:images/animated_characters/zombie/zombie_idle.png"
                    # )
                    self.player_texture = arcade.load_texture("assets/tile028.png")
                    self.player_sprite = arcade.Sprite(
                        self.player_texture, scale=TILE_SCALING
                    )
                    self.player_sprite.center_x, self.player_sprite.center_y = x, y
                    self.scene.add_sprite("PLAYER", self.player_sprite)
                elif element == "E":
                    # exit = arcade.Sprite(
                    #     ":resources:images/tiles/signExit.png", scale=TILE_SCALING
                    # )
                    self.exit_closed = arcade.load_texture("assets/tile348.png")
                    self.exit_open = arcade.load_texture("assets/tile349.png")
                    exit = arcade.Sprite(self.exit_closed, scale=TILE_SCALING)
                    exit.position = (x, y)
                    self.scene.add_sprite("EXIT", exit)
                elif element == "L":
                    self.patrol_checker = 1
                    patrol = arcade.Sprite("assets/tile322.png", scale=TILE_SCALING)
                    patrol.center_x, patrol.center_y = x, y
                    patrol.change_x, patrol.change_y = 0, -2
                    self.scene.add_sprite("PATROL", patrol)

    def setup(self):
        # Set background colour
        self.background_color = arcade.csscolor.BLACK

        # Set BGM
        self.bgm_handler = arcade.play_sound(self.bgm, loop=True, volume=0.15)

        # Initialise Scene and SpriteLists used
        self.scene = arcade.Scene()
        self.scene.add_sprite_list("WALLS", use_spatial_hash=True)
        self.scene.add_sprite_list("COINS", use_spatial_hash=True)

        # Call map parser to load scene
        self.setup_map()

        # Inititialise physics engine
        self.physics_engine = arcade.PhysicsEngineSimple(
            self.player_sprite, self.scene["WALLS"]
        )

        # Initialise cameras
        self.camera = arcade.Camera2D()
        self.gui_camera = arcade.Camera2D()

        # Initialise score as 0
        self.score = 0
        self.door_open_count = 0
        self.animation_timer = 0
        self.animation_state = 0

        # Position the score variable on top left corner
        self.score_text = arcade.Text(
            f"SCORE: {self.score}", x=0, y=(SCREEN_HEIGHT - 15)
        )

    def on_update(self, delta_time):
        # Activate the physics engine for each update
        self.physics_engine.update()

        # Set first camera to track Player
        self.camera.position = self.player_sprite.position

        # Create list for 'obtained' coins
        coin_hit_list = arcade.check_for_collision_with_list(
            self.player_sprite, self.scene["COINS"]
        )

        # Create patrol interaction
        if self.patrol_checker == 1:
            for patrol in self.scene["PATROL"]:
                patrol.center_x += patrol.change_x
                patrol.center_y += patrol.change_y
                if arcade.check_for_collision_with_list(patrol, self.scene["WALLS"]):
                    patrol.center_x -= patrol.change_x
                    patrol.center_y -= patrol.change_y

                    new_direction = random.choice([(0, 2), (2, 0), (0, -2), (-2, 0)])
                    patrol.change_x, patrol.change_y = (
                        new_direction[0],
                        new_direction[1],
                    )

            patrol_collision = arcade.check_for_collision_with_list(
                self.player_sprite, self.scene["PATROL"]
            )
            for hit in patrol_collision:
                hit.remove_from_sprite_lists()
                arcade.play_sound(self.defeat_sound)
                self.setup()
                arcade.stop_sound(self.bgm_handler)

        # Remove 'obtained' coins from overworld
        for coin in coin_hit_list:
            coin.remove_from_sprite_lists()
            arcade.play_sound(self.collect_coin_sound)
            self.score += 75
            self.score_text.text = f"SCORE: {self.score}"

        for exit in self.scene["EXIT"]:
            if len(self.scene["COINS"]) == 0:
                exit.texture = self.exit_open
                if self.door_open_count == 0:
                    self.door_open_count = 1
                    arcade.play_sound(self.door_sound)
            else:
                exit.texture = self.exit_closed

        # Check for win condition before allowing exit
        if len(self.scene["COINS"]) == 0:
            exit_check = arcade.check_for_collision_with_list(
                self.player_sprite, self.scene["EXIT"]
            )
            for exit in exit_check:
                exit.remove_from_sprite_lists()
                arcade.play_sound(self.exit_sound)
                self.setup()
                arcade.stop_sound(self.bgm_handler)
                # COMPLETE STAGE

        # Animation
        if self.animation_timer < 40:
            self.animation_timer += 1
        else:
            self.animation_timer = 0
            if self.animation_state == 0:
                self.animation_state = 1
                for coin in self.scene["COINS"]:
                    coin.texture = self.coin_anim_1
            elif self.animation_state == 1:
                self.animation_state = 0
                for coin in self.scene["COINS"]:
                    coin.texture = self.coin_anim_2

    def on_draw(self):
        # Set background first
        self.clear()

        # Call first camera to draw view
        self.camera.use()
        self.scene.draw()

        # Call second (static) camera to draw score
        self.gui_camera.use()
        self.score_text.draw()

    def on_key_press(self, key, modifiers):
        # Key press logic
        if key == arcade.key.ESCAPE:
            self.setup()
            arcade.stop_sound(self.bgm_handler)
        elif key == arcade.key.UP:
            self.player_sprite.change_y = PLAYER_MOVEMENT_SPEED
            self.player_sprite.change_x = 0
        elif key == arcade.key.DOWN:
            self.player_sprite.change_y = -PLAYER_MOVEMENT_SPEED
            self.player_sprite.change_x = 0
        elif key == arcade.key.LEFT:
            self.player_sprite.change_x = -PLAYER_MOVEMENT_SPEED
            self.player_sprite.change_y = 0
        elif key == arcade.key.RIGHT:
            self.player_sprite.change_x = PLAYER_MOVEMENT_SPEED
            self.player_sprite.change_y = 0

    def on_key_release(self, key, modifiers):
        # Key release logic
        if key == arcade.key.UP:
            self.player_sprite.change_y = 0
        elif key == arcade.key.DOWN:
            self.player_sprite.change_y = 0
        if key == arcade.key.LEFT:
            self.player_sprite.change_x = 0
        elif key == arcade.key.RIGHT:
            self.player_sprite.change_x = 0


def main():
    print("Hello from pre-kickoff!")
    window = GameView()
    window.setup()
    arcade.run()
    print(arcade.__version__)


if __name__ == "__main__":
    main()
