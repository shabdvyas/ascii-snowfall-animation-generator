# ASCII Snowfall Animation Generator
# Drifting flakes, wind gusts and a growing snow layer.
import math
import random

FLAKE_CHARS = {1: ".", 2: "*", 3: "❄"}

class Flake:
    def __init__(self, rng, width, height):
        self.width = width
        self.height = height
        self.reset(rng, anywhere=True)

    def reset(self, rng, anywhere=False):
        self.x = rng.uniform(0, self.width - 1)
        self.y = rng.uniform(0, self.height - 2) if anywhere else 0.0
        self.size = rng.choice([1, 1, 2, 2, 3])
        self.speed = 0.35 + self.size * 0.22 + rng.uniform(0, 0.25)
        self.phase = rng.uniform(0, math.tau)

    def fall(self, wind, tick):
        sway = math.sin(tick * 0.35 + self.phase) * 0.45
        self.x = (self.x + wind + sway) % self.width
        self.y += self.speed
        return self.y >= self.height - 1

class Snowfall:
    def __init__(self, width=64, height=22, flakes=90, seed=5):
        self.width = width
        self.height = height
        self.rng = random.Random(seed)
        self.flakes = [Flake(self.rng, width, height) for _ in range(flakes)]
        self.ground = [0.0] * width
        self.tick = 0
        self.landed = 0

    def wind(self):
        return math.sin(self.tick * 0.08) * 0.8

    def step(self):
        self.tick += 1
        wind = self.wind()
        for flake in self.flakes:
            if flake.fall(wind, self.tick):
                col = int(flake.x) % self.width
                self.ground[col] = min(4.0, self.ground[col] + 0.12 * flake.size)
                self.landed += 1
                flake.reset(self.rng)
        self.ground = [max(0.0, g - 0.004) for g in self.ground]

    def render(self):
        grid = [[" "] * self.width for _ in range(self.height)]
        for x, depth in enumerate(self.ground):
            rows = int(round(depth))
            for r in range(rows):
                grid[self.height - 1 - r][x] = "_" if r == rows - 1 else "#"
        for flake in self.flakes:
            x, y = int(flake.x), int(flake.y)
            if 0 <= x < self.width and 0 <= y < self.height:
                if grid[y][x] == " ":
                    grid[y][x] = FLAKE_CHARS[flake.size]
        return ["".join(row).rstrip() for row in grid]

    def statistics(self):
        avg = sum(self.ground) / len(self.ground)
        covered = sum(1 for g in self.ground if g > 0.5)
        return {"tick": self.tick, "landed": self.landed,
                "avg_depth": round(avg, 2),
                "max_depth": round(max(self.ground), 2),
                "covered_columns": covered,
                "wind": round(self.wind(), 2)}

def main():
    snow = Snowfall()
    for frame in range(1, 5):
        for _ in range(18):
            snow.step()
        print(f"--- frame {frame} ---")
        print("\n".join(snow.render()))
        print(snow.statistics(), "\n")

if __name__ == "__main__":
    main()
