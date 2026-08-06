import pygame


class Transition:

    def __init__(self, screen):

        self.screen = screen
        self.enabled = True

        self.alpha = 0
        self.speed = 15


    def fade_out(self):

        if not self.enabled:
            return

        overlay = pygame.Surface(self.screen.get_size())
        overlay.fill((0,0,0))

        for alpha in range(0,255,self.speed):

            overlay.set_alpha(alpha)

            self.screen.blit(overlay,(0,0))
            pygame.display.flip()

            pygame.time.delay(5)



    def fade_in(self):

        if not self.enabled:
            return

        overlay = pygame.Surface(self.screen.get_size())
        overlay.fill((0,0,0))

        for alpha in range(255,0,-self.speed):

            overlay.set_alpha(alpha)

            self.screen.blit(overlay,(0,0))
            pygame.display.flip()

            pygame.time.delay(5)



    def toggle(self):

        self.enabled = not self.enabled