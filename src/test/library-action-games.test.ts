import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";
import { describe, expect, it } from "vitest";

type PublisherGame = { title: string; url: string; category: string; cover: string };
const games = JSON.parse(readFileSync("games-manifest.json", "utf8")) as string[];
const additions = JSON.parse(readFileSync("public/calc/action-games.json", "utf8")) as PublisherGame[];
const artwork = JSON.parse(readFileSync("public/calc/game-art-manifest.json", "utf8")) as Record<string, string | null>;
const html = readFileSync("public/calc/library.html", "utf8");
const definition = (pattern: RegExp) => {
  const match = html.match(pattern);
  if (!match) throw new Error("Missing library game rule");
  return match[0];
};
const rules = runInNewContext([
  `const publisherGames = new Map(${JSON.stringify(additions)}.map((g, rank) => [g.url, {...g, rank}]));`,
  'const newGamePaths = new Set(); const newGameKeys = new Set(); const gameTitleOverrides = new Map();',
  'const gameCategoryGroups = { action: [], shooting: [] }; const gameCategoryRanks = { action: new Map(), shooting: new Map() };',
  definition(/function normalizeGameName\(name\) \{[\s\S]*?\n    \}/),
  definition(/function isNewGame\(title, filename = ""\) \{[\s\S]*?\n    \}/),
  definition(/function getGameCategoryRank\(title, filename, category\) \{[\s\S]*?\n    \}/),
  '{ isNewGame, getGameCategoryRank }',
].join("\n")) as {
  isNewGame: (title: string, url: string) => boolean;
  getGameCategoryRank: (title: string, url: string, category: string) => number;
};

describe("Publisher action and shooting additions", () => {
  it("adds at least 100 distinct action/shooting games to the existing manifest", () => {
    expect(additions.length).toBeGreaterThanOrEqual(100);
    expect(new Set(additions.map((game) => game.url)).size).toBe(additions.length);
    expect(new Set(additions.map((game) => game.title.toLowerCase())).size).toBe(additions.length);
    for (const game of additions) {
      expect(games.slice(1133)).toContain(game.url);
      expect(["Action", "Shooting"]).toContain(game.category);
      expect(new URL(game.url).hostname).toBe("html5.gamemonetize.co");
    }
  });

  it("gives every added game a matching cover", () => {
    for (const game of additions) {
      expect(game.cover).toMatch(/^https:\/\//);
      expect(artwork[game.url]).toBe(game.cover);
    }
  });

  it("keeps added games in New Games even when their display names change", () => {
    for (const game of additions) expect(rules.isNewGame("Renamed game", game.url)).toBe(true);
  });

  it("includes all new games in Action and shooters in Shooting", () => {
    for (const game of additions) {
      expect(rules.getGameCategoryRank(game.title, game.url, "action")).toBeGreaterThanOrEqual(0);
      expect(rules.getGameCategoryRank(game.title, game.url, "shooting") >= 0).toBe(game.category === "Shooting");
    }
  });

  it("leaves the existing PokéRogue launcher and artwork unchanged", () => {
    expect(games[972]).toBe("./additions/pokerogue/index.html");
    expect(artwork["./additions/pokerogue/index.html"]).toBe("https://pokerogue.net/logo512.png");
  });
});