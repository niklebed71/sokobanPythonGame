import pygame

class Sokoban:
    def __init__(self):
        pygame.init() # Initialize the Pygame library

        self.lataa_kuvat() # Load required images
        self.uusi_peli() # Start a new game

        self.korkeus = len(self.kartta) # Get map height by counting rows
        self.leveys = len(self.kartta[0]) # Get map width by counting columns of the first row
        self.skaala = self.kuvat[0].get_width() # Calculate cell size based on image dimensions

        nayton_korkeus = self.skaala * self.korkeus # Calculate screen height using scale and number of rows
        nayton_leveys = self.skaala * self.leveys # Calculate screen width using scale and number of columns
        self.naytto = pygame.display.set_mode((nayton_leveys, nayton_korkeus + self.skaala)) # Set up window size including extra space below

        self.fontti = pygame.font.SysFont("Arial", 24) # Define font for displaying text

        pygame.display.set_caption("Sokoban") # Set window caption

        self.silmukka() # Enter the main game loop (silmukka)

    def lataa_kuvat(self):
        self.kuvat = [] # Store loaded images
        for nimi in ["lattia", "seina", "kohde", "laatikko", "robo", "valmis", "kohderobo"]:
            self.kuvat.append(pygame.image.load(nimi + ".png")) # Load each image and append to the list

    def uusi_peli(self): # Start a new game session (uusi_peli)
        self.kartta = [
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
            [1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1],
            [1, 2, 3, 0, 0, 0, 1, 0, 0, 1, 2, 3, 0, 0, 0, 0, 1],
            [1, 0, 0, 1, 2, 3, 0, 2, 3, 0, 0, 0, 1, 0, 0, 0, 1],
            [1, 0, 4, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1],
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
        ] # Level layout represented as a list
        self.siirrot = 0 # Reset move counter (self.siirrot = 0)

    def silmukka(self): # Main game loop (silmukka)
        while True:
            self.tutki_tapahtumat() # Continually poll events (waiting for input from user)
            self.piirra_naytto() # Redraw the screen with updated map and interface elements

    def tutki_tapahtumat(self): # Handle keyboard inputs
        for tapahtuma in pygame.event.get():
            if tapahtuma.type == pygame.KEYDOWN:
                if tapahtuma.key == pygame.K_LEFT:
                    self.liiku(0, -1)
                elif tapahtuma.key == pygame.K_RIGHT:
                    self.liiku(0, 1)
                elif tapahtuma.key == pygame.K_UP:
                    self.liiku(-1, 0)
                elif tapahtuma.key == pygame.K_DOWN:
                    self.liiku(1, 0)

                if tapahtuma.key == pygame.K_F2:
                    self.uusi_peli()
                elif tapahtuma.key == pygame.K_ESCAPE:
                    exit()

            if tapahtuma.type == pygame.QUIT:
                exit()

    def liiku(self, liike_y, liike_x): # Movement logic (liiku)
        if self.peli_lapi(): # First check if the level is already complete (peli_lapi())
            return

        robon_vanha_y, robon_vanha_x = self.etsi_robo() # Find robot's current position (etsi_robo())
        robon_uusi_y = robon_vanha_y + liike_y
        robon_uusi_x = robon_vanha_x + liike_x

        if self.kartta[robon_uusi_y][robon_uusi_x] == 1: # If moving onto a wall (value 1), block movement
            return

        if self.kartta[robon_uusi_y][robon_uusi_x] in [3, 5]: # If moving onto a box or box-on-target
            laatikon_uusi_y = robon_uusi_y + liike_y
            laatikon_uusi_x = robon_uusi_x + liike_x

            if self.kartta[laatikon_uusi_y][laatikon_uusi_x] in [1, 3, 5]: # Blocked by walls or other objects
                return

            self.kartta[robon_uusi_y][robon_uusi_x] -= 3 # Remove box or box-on-target from its previous spot
            self.kartta[laatikon_uusi_y][laatikon_uusi_x] += 3 # Add box or box-on-target to new location

        self.kartta[robon_vanha_y][robon_vanha_x] -= 4 # Erase old robot position
        self.kartta[robon_uusi_y][robon_uusi_x] += 4 # Move robot to new coordinates

        self.siirrot += 1 # Increment move counter

    def etsi_robo(self): # Search for robot's positional coordinates
        for y in range(self.korkeus):
            for x in range(self.leveys):
                if self.kartta[y][x] in [4, 6]: # Cells containing values 4 or 6 represent robot positions
                    return (y, x)

    def piirra_naytto(self): # Render the screen (piirra_naytto)
        self.naytto.fill((0, 0, 0)) # Clear screen with black background

        for y in range(self.korkeus):
            for x in range(self.leveys):
                ruutu = self.kartta[y][x] # Draw each tile according to its type
                self.naytto.blit(self.kuvat[ruutu], (x * self.skaala, y * self.skaala))

        # Display information about moves made
        teksti = self.fontti.render("Moves: " + str(self.siirrot), True, (255, 0, 0))
        self.naytto.blit(teksti, (25, self.korkeus * self.skaala + 10))

        # Display control hints
        teksti = self.fontti.render("F2 = New Game", True, (255, 0, 0))
        self.naytto.blit(teksti, (200, self.korkeus * self.skaala + 10))

        teksti = self.fontti.render("ESC = Exit Game", True, (255, 0, 0))
        self.naytto.blit(teksti, (400, self.korkeus * self.skaala + 10))

        if self.peli_lapi(): # Check if the game is over (peli_lapi)
            teksti = self.fontti.render("Congratulations, you've solved the puzzle!", True, (255, 0, 0))
            teksti_x = self.skaala * self.leveys / 2 - teksti.get_width() / 2
            teksti_y = self.skaala * self.korkeus / 2 - teksti.get_height() / 2
            pygame.draw.rect(self.naytto, (0, 0, 0), (teksti_x, teksti_y, teksti.get_width(), teksti.get_height())) # Draw black rectangle around win message
            self.naytto.blit(teksti, (teksti_x, teksti_y))

        pygame.display.flip() # Update screen contents

    def peli_lapi(self): # Check if all boxes are placed correctly
        for y in range(self.korkeus):
            for x in range(self.leveys):
                if self.kartta[y][x] in [2, 6]: # If empty goals remain (2) or incorrectly positioned boxes exist (6)
                    return False # The game continues
        return True # All boxes are properly placed, game ends successfully

if __name__ == "__main__":
    Sokoban()