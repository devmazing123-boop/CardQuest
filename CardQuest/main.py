"""CardQuest for Thumby Color - MicroPython."""

#thumby game engine and hardware controls
import engine_main
import engine
import engine_io
from engine_nodes import CameraNode, Sprite2DNode, Text2DNode, Rectangle2DNode
from engine_resources import TextureResource
from engine_math import Vector2
from engine_draw import Color, set_background_color
from random import getrandbits
from time import sleep_ms, ticks_ms, ticks_add, ticks_diff
import os

#file paths and game settings
ART = "/Games/CardQuest/art/"
AUDIO = "/Games/CardQuest/audio/"
GRID = 4
STARTING_LIVES = 6  #six hearts to start with
MISTAKES_PER_HEART = 2  #two mistakes per heart
SOUND = True  #set to false to mute sound
HAPTICS = True  #set to false to stop haptics
TEST_DEAL = False  #set to true for test deck
#milliseconds for each animation frame
FRONT_TIMES = (50, 50, 50, 40, 50, 70, 70, 120)
BACK_TIMES = (50, 70, 50, 40, 50, 50, 50)
WRONG_TIMES = (40, 70, 70, 650, 70, 70, 40)
CORRECT_TIMES = (50, 70, 100, 100, 100, 70, 50)
LIFE_LOST_TIMES = (60, 60, 80, 80, 80, 40)
HIGHLIGHT_MS = 100
START_FPS = 10.0
FLIP_VIBRATE_MS = 65
MATCH_VIBRATE_MS = 200
HEART_SHAKE_MS = 340
HEART_SHAKE_FRAME_MS = 45
FADE_OUT_MS = 400
FADE_IN_MS = 450
ENTRY_FIRST_MS = 200
ENTRY_STEP_MS = 20
ENTRY_FINAL_MS = 30

#these paths replace the original 129-frame bmp, which was too large
#coordinates are top-left positions on the 128x128 screen
DEAL_PATHS = (
    ((54, 45), (54, 38), (53, 25), (49, 13), (37, 8), (25, 8), (17, 9), (10, 10)),
    ((56, 48), (58, 43), (62, 34), (63, 25), (57, 18), (49, 14), (43, 12), (38, 10)),
    ((57, 51), (62, 49), (70, 44), (77, 37), (76, 27), (72, 19), (69, 14), (66, 10)),
    ((59, 54), (66, 54), (79, 53), (91, 49), (96, 37), (96, 25), (95, 17), (94, 10)),
    ((56, 56), (61, 58), (70, 62), (79, 63), (86, 57), (90, 49), (92, 43), (94, 38)),
    ((53, 57), (55, 62), (60, 70), (67, 77), (77, 76), (85, 72), (90, 69), (94, 66)),
    ((50, 59), (50, 66), (51, 79), (55, 91), (67, 96), (79, 96), (87, 95), (94, 94)),
    ((48, 56), (46, 61), (42, 70), (41, 79), (47, 86), (55, 90), (61, 92), (66, 94)),
    ((47, 53), (42, 55), (34, 60), (27, 67), (28, 77), (32, 85), (35, 90), (38, 94)),
    ((45, 50), (38, 50), (25, 51), (13, 55), (8, 67), (8, 79), (9, 87), (10, 94)),
    ((48, 48), (43, 46), (34, 42), (25, 41), (18, 47), (14, 55), (12, 61), (10, 66)),
    ((51, 47), (49, 42), (44, 34), (37, 27), (27, 28), (19, 32), (14, 35), (10, 38)),
    ((53, 50), (53, 47), (52, 43), (51, 39), (47, 37), (43, 37), (40, 38), (38, 38)),
    ((54, 53), (57, 53), (61, 52), (65, 51), (67, 47), (67, 43), (66, 40), (66, 38)),
    ((51, 54), (51, 57), (52, 61), (53, 65), (57, 67), (61, 67), (64, 66), (66, 66)),
    ((50, 51), (47, 51), (43, 52), (39, 53), (37, 57), (37, 61), (38, 64), (38, 66)),
)
DEAL_ORDER = (0, 1, 2, 3, 7, 11, 15, 14, 13, 12, 8, 4, 5, 6, 10, 9)

#converting top-left pixels to centered engine coordinates
#24x24 card center is at (x + 12, y + 12)
def card_pos(x, y):
    return x - 52, y - 52


CARD_X = (-42, -14, 14, 42)
CARD_Y = (-42, -14, 14, 42)
TRANSPARENT = Color(0xF81F)
WHITE = Color(0xFFFF)
LIVES_Y = -59
LIFE_HEART_X = (-4, 4, 12, 20, 28, 36)
LIFE_HEART_Y = -59
#keep the actual filenames from the art folder, including sheild typos
CARD_FILES = (
    ("CrownCard.bmp", "CrownFlipFront.bmp", "CrownFlipBack.bmp"),
    ("DiamondCard.bmp", "DiamondFlipFront.bmp", "DiamondFlipBack.bmp"),
    ("HeartCard.bmp", "HeartFlipFront.bmp", "HeartFlipBack.bmp"),
    ("HourGlassCard.bmp", "HourGlassFlipFront.bmp", "HourGlassFlipBack.bmp"),
    ("PotionCard.bmp", "PotionFlipFront.bmp", "PotionFlipBack.bmp"),
    ("ShieldCard.bmp", "SheildFlipFront.bmp", "SheildFlipBack.bmp"),
    ("StarCard.bmp", "StarFlipFront.bmp", "StarFlipBack.bmp"),
    ("SwordCard.bmp", "SwordFlipFront.bmp", "SwordFlipBack.bmp"),
)

BACKGROUND_FILE = "GameBackground.bmp"
START_FILE = "StartScreen.bmp"
CARD_BACK_FILE = "GameCardBack.bmp"
HIGHLIGHT_FILE = "HighLightCard.bmp"
WRONG_FILE = "WrongMatchRedX.bmp"
CORRECT_FILE = "CorrectMatchStarsCheckMark.bmp"
LIVES_FILE = "Lives_Updated.bmp"
LIFE_LOST_FILE = "LifeLost.bmp"
WIN_FILE = "YouWin.bmp"
LOSE_FILE = "YouLose.bmp"

SOUND_FILES = {
    "background": "GameBackground.wav",
    "move": "Move.wav",
    "select": "Select.wav",
    "match": "CorrectMatch.wav",
    "wrong": "WrongMatch.wav",
    "win": "WinTheme.wav",
    "lose": "LoseTheme.wav",
}


#catch missing files before opening the game
def check_files():

    files = [BACKGROUND_FILE, START_FILE, CARD_BACK_FILE, HIGHLIGHT_FILE,
             WRONG_FILE, CORRECT_FILE, LIVES_FILE, LIFE_LOST_FILE,
             WIN_FILE, LOSE_FILE]
    for group in CARD_FILES:
        files.extend(group)
    missing = []
    for name in files:
        try:
            os.stat(ART + name)
        except OSError:
            missing.append(name)
    if missing:
        print("Missing artwork in", ART)
        for name in missing:
            print(" -", name)
        raise OSError("Upload missing art files to folder")

    if SOUND:
        missing_sound = []
        for name in SOUND_FILES.values():
            try:
                os.stat(AUDIO + name)
            except OSError:
                missing_sound.append(name)
        if missing_sound:
            print("Missing sound files in", AUDIO)
            for name in missing_sound:
                print(" -", name)
            raise OSError("Upload missing sound files to folder")
        
#two copies of each card, shuffled for a new round
def create_deck():
    #deck creation
    cards = []
    for i in range(len(CARD_FILES)):
        cards.append(i)
        cards.append(i)
    #shuffle cards unless using the test deck - Fisher-Yates
    if not TEST_DEAL:
        for end in range(len(cards) - 1, 0, -1):
            choice = getrandbits(4)
            #make sure random index is in the remaining cards
            while choice > end:
                choice = getrandbits(4)
            #swap two cards
            cards[end], cards[choice] = cards[choice], cards[end]

    deck = []
    for i in range(0, len(cards), GRID):
        deck.append(cards[i:i + GRID])
    return deck


#tracking cards, cursor position, pairs, and remaining hearts 
class Round:
    def __init__(self):
        self.deck = create_deck()

        #creation of matched grid
        self.matched = []
        for i in range(GRID):
            self.matched.append([False] * GRID)

        self.row = 0
        self.col = 0
        self.first = None
        self.second = None
        self.pairs = 0
        self.tries = 0
        self.lives = STARTING_LIVES
        self.mistakes = 0

    @property
    def lost(self):
        return self.lives <= 0

    @property
    def won(self):
        return self.pairs == len(CARD_FILES)

    def move(self, row_step, col_step):
        new_row = self.row + row_step
        new_col = self.col + col_step

        if 0 <= new_row < GRID and 0 <= new_col < GRID:
            self.row = new_row
            self.col = new_col
            return True

        return False

    #determining if player can flip the selected card
    def can_select(self):
        spot = (self.row, self.col)

        if self.won or self.lost:
            return False

        if self.second is not None:
            return False

        if spot == self.first:
            return False

        if self.matched[self.row][self.col]:
            return False

        return True

    #get the card type at this pos in the deck
    def card_at(self, spot):
        return self.deck[spot[0]][spot[1]]
#manual frame timing because some frames last longer than others
class FrameSequence:
    def __init__(self):
        self.sprites = ()
        self.times = ()
        self.frame = 0
        self.next_at = 0
        self.active = False
    #starting animation from its first frame
    def start(self, sprites, times, now):
        self.sprites = sprites
        self.times = times
        self.frame = 0
        self.active = True
        self.next_at = ticks_add(now, times[0])
        for sprite in sprites:
            #disable automatic playback since the frames have different timings
            sprite.playing = False
            sprite.frame_current_x = 0
    #advancing animation once the current frame time is up
    def update(self, now):
        if not self.active:
            return False
        while ticks_diff(now, self.next_at) >= 0:
            self.frame += 1
            if self.frame == len(self.times):
                self.active = False
                return True
            for sprite in self.sprites:
                sprite.frame_current_x = self.frame
            self.next_at = ticks_add(self.next_at, self.times[self.frame])
        return False


#all on-screen sprites are created once and reused
class BoardView:
    def __init__(self, game):
        set_background_color(Color(0x0000))
        self.camera = CameraNode()
        #load all the artwork needed during gameplay
        self.load_textures()
        self.create_board()
        #setup the looping title screen animation
        self.create_start_screen()
        self.create_hearts()
        self.create_end_screen()
        self.update_cursor(game)
        self.update_text(game, "ready")

    def load_textures(self):
        self.faces = []
        self.fronts = []
        self.backs = []
        for face_file, front_file, back_file in CARD_FILES:
            self.faces.append(TextureResource(ART + face_file))
            self.fronts.append(TextureResource(ART + front_file))
            self.backs.append(TextureResource(ART + back_file))
        self.card_back = TextureResource(ART + CARD_BACK_FILE)
        self.highlight_texture = TextureResource(ART + HIGHLIGHT_FILE)
        self.wrong_texture = TextureResource(ART + WRONG_FILE)
        self.correct_texture = TextureResource(ART + CORRECT_FILE)
        self.background_texture = TextureResource(ART + BACKGROUND_FILE)
        self.lives_texture = TextureResource(ART + LIVES_FILE)
        self.life_lost_texture = TextureResource(ART + LIFE_LOST_FILE)

    def create_board(self):
        self.background = Sprite2DNode(
            position=Vector2(0, 0), texture=self.background_texture,
            transparent_color=TRANSPARENT, layer=0
        )
        #create 16 card sprites in 4x4 grid 
        self.cards = []
        for y in CARD_Y:
            for x in CARD_X:
                self.cards.append(Sprite2DNode(
                    position=Vector2(x, y), texture=self.card_back,
                    transparent_color=TRANSPARENT, frame_count_x=1,
                    frame_count_y=1, playing=False, layer=2
                ))
        #sprite used during dealing animation
        self.center_deck = Sprite2DNode(
            position=Vector2(0, 0), texture=self.card_back,
            transparent_color=TRANSPARENT,
            frame_count_x=1, frame_count_y=1,
            playing=False, layer=3, opacity=0.0
        )
        #animation of outlkine showing selected card
        self.highlight = Sprite2DNode(
            position=Vector2(CARD_X[0], CARD_Y[0]),
            texture=self.highlight_texture,
            transparent_color=TRANSPARENT, frame_count_x=16,
            frame_count_y=1, playing=False, layer=3
        )
        self.highlight_frame = 0
        self.highlight_next = ticks_add(ticks_ms(), HIGHLIGHT_MS)
        #two sprites for correct or incorrect match animations
        self.effects = []
        for _ in range(2):
            self.effects.append(Sprite2DNode(
                position=Vector2(0, 0), texture=self.wrong_texture,
                transparent_color=TRANSPARENT, frame_count_x=7,
                frame_count_y=1, playing=False, layer=4, opacity=0.0
            ))

        self.help = Text2DNode(
            position=Vector2(0, 59), color=WHITE, layer=5
        )

    def create_start_screen(self):
        self.start_backing = Rectangle2DNode(
            position=Vector2(0, 0), width=128, height=128,
            color=Color(0x0000), layer=7
        )
        self.start_texture = TextureResource(ART + START_FILE)
        self.start_sprite = Sprite2DNode(
            position=Vector2(0, 0), texture=self.start_texture,
            transparent_color=TRANSPARENT, frame_count_x=9,
            frame_count_y=1, fps=START_FPS,
            playing=True, layer=8
        )
        self.start_sprite.loop = True

    def create_hearts(self):
        #the lives bmp has 14 columns of 8px and 7 rows of 16px
        #columns 2-5 hold the white text, and 6-11 hold the hearts
        self.lives_letters = []
        for column in range(2, 6):
            letter = Sprite2DNode(
                position=Vector2(column * 8 - 52, LIVES_Y),
                texture=self.lives_texture,
                transparent_color=TRANSPARENT,
                frame_count_x=14, frame_count_y=7,
                playing=False, layer=5
            )
            letter.frame_current_x = column
            letter.frame_current_y = 0
            self.lives_letters.append(letter)

        #using the same bmp for six independent heart sprites
        self.hearts = []
        for index, x in enumerate(LIFE_HEART_X):
            heart = Sprite2DNode(
                position=Vector2(x, LIFE_HEART_Y),
                texture=self.lives_texture,
                transparent_color=TRANSPARENT,
                frame_count_x=14, frame_count_y=7,
                playing=False, layer=5
            )
            heart.frame_current_x = 6 + index
            heart.frame_current_y = 0
            self.hearts.append(heart)

        self.shaking_heart = STARTING_LIVES - 1
        self.life_lost_sprite = Sprite2DNode(
            position=Vector2(LIFE_HEART_X[5], LIFE_HEART_Y),
            texture=self.life_lost_texture,
            transparent_color=TRANSPARENT,
            frame_count_x=6, frame_count_y=1,
            scale=Vector2(1, 1), playing=False, layer=6, opacity=0.0
        )
#setup the win and lose screen sprites
    def create_end_screen(self):
        self.win_texture = TextureResource(ART + WIN_FILE)
        self.lose_texture = TextureResource(ART + LOSE_FILE)
        self.end_fade = Rectangle2DNode(
            position=Vector2(0, 0), width=128, height=128,
            color=Color(0x0000), layer=9, opacity=0.0
        )
        self.end_picture = Sprite2DNode(
            position=Vector2(0, 0), texture=self.win_texture,
            transparent_color=TRANSPARENT,
            frame_count_x=1, frame_count_y=1,
            playing=False, layer=10, opacity=0.0
        )
        self.end_text_back = Rectangle2DNode(
            position=Vector2(0, 53), width=128, height=20,
            color=Color(0x0000), layer=11, opacity=0.0
        )
        self.end_text = Text2DNode(
            position=Vector2(0, 53), text="B: replay",
            color=WHITE, layer=12, opacity=0.0
        )

    #choosing endng image based on whether the player won or not 
    def prepare_ending(self, won):
        if won:
            self.end_picture.texture = self.win_texture
        else:
            self.end_picture.texture = self.lose_texture

        #keeping everything hidden until fade away
        self.end_picture.opacity = 0.0
        self.end_text.opacity = 0.0
        self.end_text_back.opacity = 0.0
        self.end_fade.opacity = 0.0

    #fading board to black
    def fade_board(self, fraction):
        self.end_fade.opacity = max(0.0, min(1.0, fraction))

    #showing winning or losing screen
    def fade_ending(self, fraction):
        fraction = max(0.0, min(1.0, fraction))
        self.end_picture.opacity = fraction
        self.end_text_back.opacity = fraction
        self.end_text.opacity = fraction

    #hiding ending screen when replaying
    def hide_ending(self):
        self.end_picture.opacity = 0.0
        self.end_text.opacity = 0.0
        self.end_text_back.opacity = 0.0
        self.end_fade.opacity = 0.0

    def hide_start_screen(self):
        self.start_sprite.playing = False
        self.start_sprite.opacity = 0.0
        self.start_backing.opacity = 0.0
    #hide the cards and UI before the dealing animation
    def start_entry(self, now):
        self.entry_frame = 0
        self.entry_next_at = ticks_add(now, ENTRY_FIRST_MS)
        self.highlight.opacity = 0.0
        self.help.opacity = 0.0
        for sprite in self.lives_letters:
            sprite.opacity = 0.0
        for sprite in self.hearts:
            sprite.opacity = 0.0
        for sprite in self.cards:
            sprite.texture = self.card_back
            sprite.frame_count_x = 1
            sprite.frame_count_y = 1
            sprite.frame_current_x = 0
            sprite.playing = False
            sprite.opacity = 0.0
        self.center_deck.position.x = 0
        self.center_deck.position.y = 0
        self.center_deck.opacity = 1.0
    #show the last card and bring the UI back
    def finish_entry(self, now):
        final_slot = DEAL_ORDER[-1]
        last_card = self.cards[final_slot]
        x, y = DEAL_PATHS[-1][-1]
        last_card.position.x, last_card.position.y = card_pos(x, y)
        last_card.opacity = 1.0
        self.center_deck.opacity = 0.0
        self.highlight.opacity = 1.0
        self.help.opacity = 1.0
        for sprite in self.lives_letters:
            sprite.opacity = 1.0
        for sprite in self.hearts:
            sprite.opacity = 1.0
        self.highlight_next = ticks_add(now, HIGHLIGHT_MS)

    def tick_entry(self, now):
        #the last moving deck becomes the final card, with no extra deck
        while ticks_diff(now, self.entry_next_at) >= 0:
            if self.entry_frame == 128:
                self.finish_entry(now)
                return True
            self.entry_frame += 1
            card_number = (self.entry_frame - 1) // 8
            step = (self.entry_frame - 1) % 8
            x, y = DEAL_PATHS[card_number][step]

            if card_number == 15:
                sprite = self.center_deck
            else:
                sprite = self.cards[DEAL_ORDER[card_number]]

            sprite.position.x, sprite.position.y = card_pos(x, y)
            sprite.opacity = 1.0
            duration = ENTRY_FINAL_MS if step == 7 else ENTRY_STEP_MS
            self.entry_next_at = ticks_add(self.entry_next_at, duration)

        return False
    
    def start_heart_shake(self, hearts_left):
        self.shaking_heart = hearts_left - 1
        self.hearts[self.shaking_heart].position.x = LIFE_HEART_X[self.shaking_heart]

    #shake the heart after the first incorrect match 
    def tick_heart_shake(self, now, started):
        elapsed = ticks_diff(now, started)
        heart = self.hearts[self.shaking_heart]

        #put the heart back in its orignal position when done 
        if elapsed >= HEART_SHAKE_MS:
            heart.position.x = LIFE_HEART_X[self.shaking_heart]
            return True

        #move the heart left and right
        offsets = (-2, 2, -1, 1, 0)
        frame = elapsed // HEART_SHAKE_FRAME_MS
        offset = offsets[frame % len(offsets)]

        heart.position.x = LIFE_HEART_X[self.shaking_heart] + offset
        return False
    #replace the heart with the life lost animation
    def start_life_lost(self, lives_left):
        self.life_lost_sprite.position.x = LIFE_HEART_X[lives_left]
        self.life_lost_sprite.position.y = LIFE_HEART_Y
        self.hearts[lives_left].opacity = 0.0
        self.life_lost_sprite.opacity = 1.0

    def finish_life_lost(self, lives_left):
        self.life_lost_sprite.opacity = 0.0
        #row 1 has five hearts, row 2 has four, etc.
        self.hearts[lives_left].frame_current_y = STARTING_LIVES - lives_left
        self.hearts[lives_left].opacity = 1.0

    #find the card sprite based on its row and column
    def tile(self, spot):
        row = spot[0]
        col = spot[1]
        index = row * GRID + col
        return self.cards[index]

    #changing card texture and reseting its animation
    def put_texture(self, spot, texture, frames=1):
        sprite = self.tile(spot)
        sprite.texture = texture
        sprite.frame_count_x = frames
        sprite.frame_count_y = 1
        sprite.frame_current_x = 0
        sprite.playing = False
        return sprite

    #show card face down
    def show_back(self, spot):
        self.put_texture(spot, self.card_back)

    #show card face
    def show_face(self, spot, card_type):
        self.put_texture(spot, self.faces[card_type])

    def flip_front(self, spot, card_type):
        return self.put_texture(spot, self.fronts[card_type], 8)
    
    #frame animation fro turning a card back over
    def flip_back(self, spot, card_type):
        return self.put_texture(spot, self.backs[card_type], 7)
    
    #place the match effect over both selected cards
    def show_effect(self, first, second, correct):
        texture = self.correct_texture if correct else self.wrong_texture
        for sprite, spot in zip(self.effects, (first, second)):
            sprite.texture = texture
            sprite.frame_count_x = 7
            sprite.frame_current_x = 0
            sprite.playing = False
            sprite.position.x = CARD_X[spot[1]]
            sprite.position.y = CARD_Y[spot[0]]
            sprite.opacity = 1.0
        return tuple(self.effects)

    def hide_effect(self):
        for sprite in self.effects:
            sprite.opacity = 0.0
    #move the highlight to the currently selected card
    def update_cursor(self, game):
        self.highlight.position.x = CARD_X[game.col]
        self.highlight.position.y = CARD_Y[game.row]
        self.highlight.opacity = 0.0 if (game.won or game.lost) else 1.0
    #loop through the 16 frames of the highlight animation
    def tick_highlight(self, now):
        while ticks_diff(now, self.highlight_next) >= 0:
            self.highlight_frame = (self.highlight_frame + 1) % 16
            self.highlight.frame_current_x = self.highlight_frame
            self.highlight_next = ticks_add(self.highlight_next, HIGHLIGHT_MS)

    #change the instructions at the bottom of the screen
    def update_text(self, game, stage):
        if game.lost:
            self.help.text = "No lives! B: replay"
        elif game.won:
            self.help.text = "You win! B: replay"
        elif stage != "ready":
            self.help.text = "Wait..."
        elif game.first is not None:
            self.help.text = "A: second"
        else:
            self.help.text = "A: flip"

    #restore the cards and hearts for another round
    def reset(self, game):
        for row in range(GRID):
            for col in range(GRID):
                self.show_back((row, col))
        self.hide_effect()
        self.life_lost_sprite.opacity = 0.0
        self.center_deck.opacity = 0.0
        for index, sprite in enumerate(self.hearts):
            sprite.frame_current_y = 0
            sprite.position.x = LIFE_HEART_X[index]
            sprite.opacity = 1.0
        for sprite in self.lives_letters:
            sprite.opacity = 1.0
        self.update_cursor(game)
        self.update_text(game, "ready")

#handles the gameplay and when each animation should play
class CardQuest:
    def __init__(self):
        self.game = Round()
        self.view = BoardView(self.game)
        self.sequence = FrameSequence()
        self.stage = "ready"
        self.active_spot = None
        self.shake_started = None
#flip the selected card if the player can select it
    def select(self, now):
        if self.stage != "ready" or not self.game.can_select():
            return False
        spot = (self.game.row, self.game.col)
        self.active_spot = spot
        card_type = self.game.card_at(spot)
        sprite = self.view.flip_front(spot, card_type)
        self.stage = "front"
        self.sequence.start((sprite,), FRONT_TIMES, now)
        self.view.update_text(self.game, self.stage)
        return True
#wait for animations to finish before continuing gameplay
    def update(self, now):
        self.view.tick_highlight(now)
        if self.stage == "lost":
            return None
        if self.stage == "heart_shake":
            self.finish_heart_shake(now)
            return None
        if not self.sequence.update(now):
            return None

        if self.stage == "front":
            return self.finish_front(now)
        if self.stage == "correct":
            self.finish_correct()
        elif self.stage == "wrong":
            self.finish_wrong(now)
        elif self.stage == "back":
            self.finish_back(now)
        elif self.stage == "life_lost":
            self.finish_life_lost()

        self.view.update_text(self.game, self.stage)
        return None
#allow the player to move again after the heart stops shaking
    def finish_heart_shake(self, now):
        if self.view.tick_heart_shake(now, self.shake_started):
            self.stage = "ready"
            self.view.update_text(self.game, self.stage)

    #called when the card finishes flipping over
    def finish_front(self, now):
        spot = self.active_spot
        self.view.show_face(spot, self.game.card_at(spot))

        #if this is the first card, wait for the second selection
        if self.game.first is None:
            self.game.first = spot
            self.stage = "ready"
            self.view.update_text(self.game, self.stage)
            return None

        #compare the two selected cards
        self.game.second = spot
        self.game.tries += 1
        first = self.game.first
        correct = self.game.card_at(first) == self.game.card_at(spot)

        if correct:
            self.stage = "correct"
            times = CORRECT_TIMES
            event = "match"
        else:
            self.stage = "wrong"
            times = WRONG_TIMES
            event = "wrong"

        #play the matching stars or red X animation
        effects = self.view.show_effect(first, spot, correct)
        self.sequence.start(effects, times, now)
        self.view.update_text(self.game, self.stage)

        return event
#keep both matched cards face up and increase the pair count
    def finish_correct(self):
        self.view.hide_effect()
        for row, col in (self.game.first, self.game.second):
            self.game.matched[row][col] = True
        self.game.pairs += 1
        self.game.first = None
        self.game.second = None
        self.stage = "ready"
        self.view.update_cursor(self.game)

#flip both cards back over after an incorrect match
    def finish_wrong(self, now):
        self.view.hide_effect()
        first = self.game.first
        second = self.game.second
        sprite_a = self.view.flip_back(first, self.game.card_at(first))
        sprite_b = self.view.flip_back(second, self.game.card_at(second))
        self.stage = "back"
        self.sequence.start((sprite_a, sprite_b), BACK_TIMES, now)

    def finish_back(self, now):
        #only every second wrong pair costs a heart
        self.view.show_back(self.game.first)
        self.view.show_back(self.game.second)
        self.game.first = None
        self.game.second = None
        self.game.mistakes += 1
        if self.game.mistakes >= MISTAKES_PER_HEART:
            self.game.mistakes = 0
            self.game.lives -= 1
            self.stage = "life_lost"
            self.view.start_life_lost(self.game.lives)
            self.sequence.start((self.view.life_lost_sprite,), LIFE_LOST_TIMES, now)
        else:
            self.stage = "heart_shake"
            self.shake_started = now
            self.view.start_heart_shake(self.game.lives)

    def finish_life_lost(self):
        self.view.finish_life_lost(self.game.lives)
        self.stage = "lost" if self.game.lost else "ready"
        self.view.update_cursor(self.game)
#start another round without reloading all the artwork
    def replay(self):
        self.game = Round()
        self.stage = "ready"
        self.active_spot = None
        self.shake_started = None
        self.sequence.active = False
        self.view.hide_ending()
        self.view.reset(self.game)


#background music and effects use separate audio channels
class GameAudio:
    #load audio files
    def __init__(self):
        import engine_audio
        from engine_resources import WaveSoundResource
        self.audio = engine_audio
        self.sounds = {}
        for key, filename in SOUND_FILES.items():
            self.sounds[key] = WaveSoundResource(AUDIO + filename)

    def play(self, key, channel, gain=0.4, loop=False):
        result = self.audio.play(self.sounds[key], channel, loop)
        result.gain = gain
#stop allmusic and any sound from playing
    def stop_all(self):
        for channel in (0, 1, 2):
            self.audio.stop(channel)

#main loop handles the title, dealing, play, and ending screens
def run():
    engine.fps_limit(60)
    engine_io.gui_focused(False)
    engine_io.rumble(0.0)
    check_files()
    sounds = GameAudio() if SOUND else None

    match = CardQuest()
    screen = "start"
    fade_started = 0
    directions = (
        (engine_io.UP, -1, 0),
        (engine_io.DOWN, 1, 0),
        (engine_io.LEFT, 0, -1),
        (engine_io.RIGHT, 0, 1),
    )
    motor_off_at = None

    try:
        if sounds is not None:
            sounds.play("background", 0, gain=0.50, loop=True)
        while True:
            #wait for the next engine frame
            if not engine.tick():
                sleep_ms(1)
                continue
            now = ticks_ms()
            #stop vibration once the timer runs out
            if motor_off_at is not None and ticks_diff(now, motor_off_at) >= 0:
                engine_io.rumble(0.0)
                motor_off_at = None
            if engine_io.MENU.is_just_pressed:
                break
            #wait for A to be pressed on the title screen
            if screen == "start":
                if engine_io.A.is_just_pressed:
                    if sounds is not None:
                        sounds.play("select", 1, gain=0.93)
                    match.view.hide_start_screen()
                    match.view.start_entry(now)
                    screen = "entry"
                continue
            #deal all cards before allowing player movement
            if screen == "entry":
                if match.view.tick_entry(now):
                    screen = "game"
                continue
            if screen == "fade_out":
                elapsed = ticks_diff(now, fade_started)
                match.view.fade_board(elapsed / FADE_OUT_MS)
                if elapsed >= FADE_OUT_MS:
                    match.view.fade_board(1.0)
                    screen = "fade_in"
                    fade_started = now
                    if sounds is not None:
                        sounds.play("win" if match.game.won else "lose",
                                    0, gain=0.98, loop=False)
                continue
            if screen == "fade_in":
                elapsed = ticks_diff(now, fade_started)
                match.view.fade_ending(elapsed / FADE_IN_MS)
                if elapsed >= FADE_IN_MS:
                    match.view.fade_ending(1.0)
                    screen = "ending"
                continue
            if screen == "ending":
                if engine_io.B.is_just_pressed:
                    if sounds is not None:
                        sounds.stop_all()
                        sounds.play("background", 0, gain=0.50, loop=True)
                        sounds.play("select", 1, gain=0.93)
                    match.replay()
                    match.view.start_entry(now)
                    screen = "entry"
                continue
            event = match.update(now)
            if event == "match":
                if HAPTICS:
                    engine_io.rumble(1.0)
                    motor_off_at = ticks_add(now, MATCH_VIBRATE_MS)
                if sounds is not None:
                    sounds.play("match", 2, gain=0.95)
            elif event == "wrong":
                if sounds is not None:
                    sounds.play("wrong", 2, gain=0.95)
            #check for a win or loss before accepting more input
            if match.game.won or match.stage == "lost":
                screen = "fade_out"
                fade_started = now
                match.view.prepare_ending(match.game.won)
                if sounds is not None:
                    sounds.stop_all()
                continue
            #only allow controls when no animations are playing
            if match.stage == "ready":
                for button, row_step, col_step in directions:
                    if button.is_just_pressed:
                        if match.game.move(row_step, col_step):
                            match.view.update_cursor(match.game)
                            if sounds is not None:
                                sounds.play("move", 1, gain=0.90)
                        break
                if engine_io.A.is_just_pressed and match.select(now):
                    if sounds is not None:
                        sounds.play("select", 1, gain=0.93)
                    if HAPTICS and motor_off_at is None:
                        engine_io.rumble(0.75)
                        motor_off_at = ticks_add(now, FLIP_VIBRATE_MS)
    #stop audio and vibration when exiting the game
    finally:
        engine_io.rumble(0.0)
        if sounds is not None:
            sounds.stop_all()


if __name__ == "__main__":
    run()
