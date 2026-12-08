import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { runInNewContext } from "node:vm";
import { describe, expect, it } from "vitest";

type IncrementalGame = { title: string; url: string; page: string; category: string; cover: string };
const games = JSON.parse(readFileSync("games-manifest.json", "utf8")) as string[];
const additions = JSON.parse(readFileSync("public/calc/incremental-games.json", "utf8")) as IncrementalGame[];
const artwork = JSON.parse(readFileSync("public/calc/game-art-manifest.json", "utf8")) as Record<string, string | null>;
const html = readFileSync("public/calc/library.html", "utf8");
const definition = (pattern: RegExp) => {
  const match = html.match(pattern);
  if (!match) throw new Error("Missing game metadata rule");
  return match[0];
};
const rules = runInNewContext([
  `const publisherGames = new Map(${JSON.stringify(additions)}.map((game, rank) => [game.url, {...game, rank}]));`,
  "const newGamePaths = new Set(); const newGameKeys = new Set(); const gameTitleOverrides = new Map();",
  "const gameCategoryGroups = { action: [], shooting: [] }; const gameCategoryRanks = { action: new Map(), shooting: new Map() };",
  definition(/function normalizeGameName\(name\) \{[\s\S]*?\n    \}/),
  definition(/function isNewGame\(title, filename = ""\) \{[\s\S]*?\n    \}/),
  definition(/function getGameCategoryRank\(title, filename, category\) \{[\s\S]*?\n    \}/),
  definition(/function getTitle\(filename\) \{[\s\S]*?\n    \}/),
  "({ isNewGame, getGameCategoryRank, getTitle })",
].join("\n")) as {
  isNewGame: (title: string, url: string) => boolean;
  getGameCategoryRank: (title: string, url: string, category: string) => number;
  getTitle: (url: string) => string;
};

describe("Official incremental game additions", () => {
  it("adds Every Last Grain using its official demo embed", () => {
    const grain = additions.find((game) => game.title === "Every Last Grain");
    expect(grain?.url).toBe("https://itch.io/embed-upload/21183215?color=202020");
    expect(grain?.page).toBe("https://oliver-kuso.itch.io/every-last-grain");
    expect(games).toContain(grain?.url);
  });

  it("adds 20 distinct similar games after the existing entries", () => {
    expect(additions).toHaveLength(21);
    expect(new Set(additions.map((game) => game.url)).size).toBe(21);
    expect(games.slice(1133)).toEqual(additions.map((game) => game.url));
    for (const game of additions) {
      expect(new URL(game.url).hostname).toBe("itch.io");
      expect(new URL(game.url).pathname).toMatch(/^\/embed-upload\/\d+$/);
    }
  });

  it("preserves all 1133 existing game entries and PokéRogue", () => {
    const digest = createHash("sha256").update(JSON.stringify(games.slice(0, 1133))).digest("hex");
    expect(digest).toBe("49bd43df58b2366cd02c6e2f5f476a4e9922df17289008fb99c18d9e99c01262");
    expect(games[972]).toBe("./additions/pokerogue/index.html");
    expect(artwork["./additions/pokerogue/index.html"]).toBe("https://pokerogue.net/logo512.png");
  });

  it("serves the same game list in the preview and Pages", () => {
    expect(JSON.parse(readFileSync("public/calc/games-manifest.json", "utf8"))).toEqual(games);
  });

  it("maps every new game to saved artwork and its publisher title", () => {
    for (const game of additions) {
      expect(artwork[game.url]).toBe(game.cover);
      const slug = new URL(game.page).pathname.split("/").filter(Boolean).at(-1);
      const pointer = JSON.parse(readFileSync(`public/calc/art/incremental/${slug}.png.asset.json`, "utf8")) as { url: string };
      expect(new URL(game.cover).pathname).toBe(pointer.url);
      expect(rules.getTitle(game.url)).toBe(game.title);
      expect(rules.isNewGame("Renamed", game.url)).toBe(true);
      expect(rules.getGameCategoryRank(game.title, game.url, "shooting")).toBe(-1);
    }
  });
});